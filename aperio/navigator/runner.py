from __future__ import annotations

import json
import os
import time

from playwright.sync_api import sync_playwright, Page

from aperio.llm.client import LLMClient

PAUSE_SIGNALS = [
    "verify you are human",
    "please verify you're not a robot",
    "complete the security check",
    "two-factor authentication required",
    "enter your verification code",
]


class NavigatorRunner:
    """Perception-action loop that opens a real browser, analyzes the page,
    and fills application forms using LLM-powered field mapping."""

    def __init__(
        self,
        submission_package: dict,
        confidence_scores: dict,
        job_url: str,
        on_frame: callable | None = None,
        on_log: callable | None = None,
        get_correction: callable | None = None,
        get_input: callable | None = None,
    ) -> None:
        self.package = submission_package
        self.scores = confidence_scores
        self.job_url = job_url
        self.pause_reason: str | None = None
        self.log: list[str] = []
        self.on_frame = on_frame
        self.on_log = on_log
        self.get_correction = get_correction
        self.get_input = get_input
        self._cdp_session = None

    def _log(self, msg: str) -> None:
        """Append to internal log and forward to on_log callback if set."""
        self.log.append(msg)
        if self.on_log:
            self.on_log(msg)

    def _handle_screencast_frame(self, params: dict) -> None:
        """Handle a CDP screencast frame: forward to callback, ACK, and
        drain any queued user-input events.

        All CDP calls happen here (same Playwright callback context) so
        they are safe — Playwright's sync CDPSession is NOT thread-safe.
        """
        if self.on_frame:
            self.on_frame(params.get("data", ""))
        if self._cdp_session:
            try:
                self._cdp_session.send("Page.screencastFrameAck", {
                    "sessionId": params.get("sessionId", 0),
                })
            except Exception:
                pass

        # Drain queued input events (scroll / click / key from the user)
        if self.get_input and self._cdp_session:
            for _ in range(20):  # process up to 20 queued events per frame
                evt = self.get_input()
                if evt is None:
                    break
                try:
                    self._dispatch_cdp_input(evt)
                except Exception:
                    pass

    def _dispatch_cdp_input(self, evt: dict) -> None:
        """Translate a frontend input event into a CDP command."""
        cdp = self._cdp_session
        if cdp is None:
            return

        kind = evt.get("kind")

        if kind == "mouse":
            cdp.send("Input.dispatchMouseEvent", {
                "type": evt.get("action", "mousePressed"),
                "x": evt.get("x", 0),
                "y": evt.get("y", 0),
                "button": evt.get("button", "left"),
                "clickCount": evt.get("clickCount", 1),
            })

        elif kind == "scroll":
            cdp.send("Input.dispatchMouseEvent", {
                "type": "mouseWheel",
                "x": evt.get("x", 640),
                "y": evt.get("y", 450),
                "deltaX": evt.get("deltaX", 0),
                "deltaY": evt.get("deltaY", 0),
            })

        elif kind == "key":
            action = evt.get("action", "keyDown")
            params: dict = {"type": action, "key": evt.get("key", "")}
            text = evt.get("text", "")
            if text and action in ("keyDown", "char"):
                params["text"] = text
            cdp.send("Input.dispatchKeyEvent", params)

    def _extract_visible_fields(self, page: Page) -> list[dict]:
        """Use Playwright to find all visible form inputs on the page."""
        fields = page.evaluate("""() => {
            const results = [];
            const inputs = document.querySelectorAll(
                'input:not([type=hidden]):not([type=submit]):not([type=button]), textarea, select'
            );
            for (const el of inputs) {
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 || rect.height === 0) continue;
                if (window.getComputedStyle(el).display === 'none') continue;

                // Find label text
                let label = '';
                if (el.id) {
                    const lbl = document.querySelector(`label[for="${el.id}"]`);
                    if (lbl) label = lbl.textContent.trim();
                }
                if (!label && el.closest('label')) {
                    label = el.closest('label').textContent.trim();
                }
                if (!label && el.getAttribute('aria-label')) {
                    label = el.getAttribute('aria-label');
                }
                if (!label && el.placeholder) {
                    label = el.placeholder;
                }
                // Check preceding sibling or parent for label-like text
                if (!label) {
                    const prev = el.previousElementSibling;
                    if (prev && (prev.tagName === 'LABEL' || prev.tagName === 'SPAN' || prev.tagName === 'DIV')) {
                        label = prev.textContent.trim();
                    }
                }

                // Get select options
                let options = [];
                if (el.tagName === 'SELECT') {
                    options = Array.from(el.options).map(o => ({
                        value: o.value, text: o.textContent.trim()
                    })).filter(o => o.value);
                }

                results.push({
                    tag: el.tagName.toLowerCase(),
                    type: el.type || 'text',
                    id: el.id || '',
                    name: el.name || '',
                    label: label.substring(0, 200),
                    placeholder: (el.placeholder || '').substring(0, 100),
                    required: el.required || el.getAttribute('aria-required') === 'true',
                    value: el.value || '',
                    options: options,
                    selector: el.id ? `#${el.id}` : (el.name ? `[name="${el.name}"]` : ''),
                });
            }
            return results;
        }""")
        return fields

    def _ask_llm_for_mapping(self, fields: list[dict], profile: dict) -> list[dict]:
        """Send field labels + profile to LLM, get back value mappings."""
        llm = LLMClient()

        field_descriptions = []
        for i, f in enumerate(fields):
            tag = f.get('tag', 'input')
            desc = f"Field {i}: tag={tag}, label=\"{f['label']}\", type={f['type']}, required={f['required']}"
            if f['placeholder']:
                desc += f", placeholder=\"{f['placeholder']}\""
            if f['options']:
                opts = [o['text'] for o in f['options'][:10]]
                desc += f", options={opts}"
            if f['value']:
                desc += f", current_value=\"{f['value']}\""
            field_descriptions.append(desc)

        # Build rich profile context for open-ended questions
        skills = profile.get('skills', '')
        if isinstance(skills, list):
            skills = ', '.join(skills)
        experience = profile.get('experience_json', '')
        if isinstance(experience, (dict, list)):
            experience = json.dumps(experience)
        education = profile.get('education_json', '')
        if isinstance(education, (dict, list)):
            education = json.dumps(education)

        prompt = f"""You are filling out a job application form. Analyze each field and decide what value to fill in.

CANDIDATE PROFILE:
- Name: {profile.get('name', 'N/A')}
- Email: {profile.get('email', 'N/A')}
- Phone: {profile.get('phone', 'N/A')}
- Location: {profile.get('location', 'N/A')}
- LinkedIn: {profile.get('linkedin_url', 'N/A')}
- Skills: {skills or 'N/A'}
- Experience: {(str(experience) or 'N/A')[:600]}
- Education: {(str(education) or 'N/A')[:300]}

GENERATED CONTENT:
- Resume: {(self.package.get('resume', '') or '')[:500]}
- Cover Letter: {(self.package.get('cover_letter', '') or '')[:500]}

FORM FIELDS:
{chr(10).join(field_descriptions)}

For each field, return a JSON array of objects with:
- "index": the field number
- "value": the string to fill in. If the profile does not have relevant data for a field, use "No data" as the value. NEVER leave value as an empty string — always fill something.
- "action": "fill" for text inputs/textareas, "select" for dropdowns, "skip" ONLY for file uploads

Rules:
- Match fields to profile data intelligently (e.g. "First Name" gets the first name from the full name)
- For textarea fields (tag=textarea), write a substantive answer based on the question in the label. Use the candidate's skills, experience, and cover letter to compose a relevant 2-4 sentence response. NEVER leave a textarea empty if you can infer an answer from the profile.
- For open-ended questions like "Why are you interested?", "Tell us about yourself", "Additional information", etc., write a thoughtful response using the candidate's background.
- For dropdowns, pick the closest matching option value
- For "How did you hear about us" type questions, use "LinkedIn"
- For salary/compensation questions, write "Open to discussion"
- For "Are you authorized to work" type questions, answer "Yes"
- Leave file upload fields as "skip"
- If a field already has a value filled in, skip it

Return ONLY the JSON array, no other text."""

        try:
            result = llm.complete_json(prompt)
            return result if isinstance(result, list) else []
        except Exception as e:
            self._log(f"  LLM mapping error: {str(e)[:200]}")
            return []

    def _fill_uncovered_fields(
        self,
        page: Page,
        uncovered: list[tuple[int, dict]],
        profile: dict,
        resume_path: str = "",
    ) -> int:
        """Batch-ask the LLM about fields it missed in the first pass, then fill them."""
        llm = LLMClient()
        skills = profile.get("skills", [])
        if isinstance(skills, list):
            skills = ", ".join(skills)

        field_descriptions = []
        for local_idx, (orig_idx, f) in enumerate(uncovered):
            label = f.get("label") or f.get("placeholder") or f.get("name") or ""
            desc = f"Field {local_idx}: label=\"{label}\", type={f.get('type', 'text')}, required={f.get('required', False)}"
            if f.get("options"):
                desc += f", options={[o['text'] for o in f['options'][:8]]}"
            field_descriptions.append(desc)

        prompt = f"""You are filling a job application form. These fields were not answered yet — provide a value for each one.

CANDIDATE:
- Name: {profile.get('name', '')}
- Email: {profile.get('email', '')}
- Phone: {profile.get('phone', '')}
- Location: {profile.get('location', '')}
- LinkedIn: {profile.get('linkedin_url', '')}
- Skills: {skills}

UNANSWERED FIELDS:
{chr(10).join(field_descriptions)}

Return a JSON array with one object per field:
- "index": the field number from above
- "value": a professional, specific answer. Use profile data where relevant. For open questions write 2-3 sentences. NEVER return empty string.
- "action": "fill" for text/textarea, "select" for dropdowns

Return ONLY the JSON array."""

        filled = 0
        try:
            mappings = llm.complete_json(prompt)
            if not isinstance(mappings, list):
                return 0
            for m in mappings:
                local_idx = m.get("index", -1)
                if local_idx < 0 or local_idx >= len(uncovered):
                    continue
                _, field = uncovered[local_idx]
                value = m.get("value", "")
                action = m.get("action", "fill")
                if value and action != "skip":
                    if self._fill_field_by_selector(page, field, value, action, resume_path=resume_path):
                        filled += 1
                        time.sleep(0.3)
        except Exception as e:
            self._log(f"  Second-pass LLM error: {str(e)[:120]}")
        return filled

    def _fill_field_by_selector(self, page: Page, field: dict, value: str, action: str, resume_path: str = "") -> bool:
        """Fill a single field using its selector."""
        label = field.get("label", "")

        # Handle file upload fields before the skip/empty-value guard
        if field.get("type") == "file":
            if resume_path and os.path.isfile(resume_path):
                selector = field.get("selector") or (
                    f"#{field['id']}" if field.get("id") else f"[name=\"{field['name']}\"]"
                )
                page.set_input_files(selector, resume_path)
                self._log(f"    Uploaded resume to '{label}': {resume_path}")
                return True
            self._log(f"    Skipped file (no resume_path): {label}")
            return False

        if action == "skip" or not value:
            return False

        selector = field.get("selector", "")

        if not selector:
            # Try building a selector from what we have
            if field.get("id"):
                selector = f"#{field['id']}"
            elif field.get("name"):
                selector = f"[name=\"{field['name']}\"]"
            else:
                self._log(f"    No selector for: {label}")
                return False

        try:
            el = page.query_selector(selector)
            if not el:
                # Try looser matching via label text
                if label:
                    el = page.get_by_label(label).first
                if not el:
                    self._log(f"    Element not found: {label} ({selector})")
                    return False

            if action == "select" and field.get("options"):
                # Find closest matching option
                best = None
                value_lower = value.lower()
                for opt in field["options"]:
                    if value_lower in opt["text"].lower() or value_lower in opt["value"].lower():
                        best = opt["value"]
                        break
                if best:
                    page.select_option(selector, value=best)
                else:
                    page.select_option(selector, index=1)  # Pick first non-empty
                self._log(f"    Selected '{label}' = {value[:60]}")
            else:
                # Clear and type (more realistic than fill)
                el.click()
                el.fill("")
                el.type(value, delay=30)
                self._log(f"    Typed '{label}' = {value[:60]}{'...' if len(value) > 60 else ''}")

            return True
        except Exception as e:
            self._log(f"    Error on '{label}': {str(e)[:120]}")
            return False

    def check_pause_signals(self, page: Page) -> str | None:
        """Check visible page text for signals that require human intervention.

        Only checks the visible text content (innerText), not script tags
        or hidden HTML attributes, to avoid false positives from reCAPTCHA
        scripts embedded on most modern pages.
        """
        try:
            visible_text = page.evaluate("() => document.body.innerText").lower()
        except Exception:
            return None
        for signal in PAUSE_SIGNALS:
            if signal in visible_text:
                return f"Detected: {signal}"
        return None

    def run(self, profile: dict, headless: bool = False) -> dict:
        """Launch browser, navigate to job URL, analyze the page, and fill fields.

        Steps:
        1. Open browser and navigate to job URL
        2. Find and click Apply button if present
        3. Extract all visible form fields from the live DOM
        4. Send fields + profile to LLM for intelligent mapping
        5. Fill each field with the mapped values
        6. Handle multi-page forms (click Next and repeat)
        """
        self.log = []
        self._log(f"Launching browser...")

        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=headless,
                slow_mo=500,
            )
            context = browser.new_context(
                viewport={"width": 1280, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()

            # Start CDP screencast if a frame callback is registered
            if self.on_frame:
                self._cdp_session = context.new_cdp_session(page)
                self._cdp_session.on("Page.screencastFrame", self._handle_screencast_frame)
                self._cdp_session.send("Page.startScreencast", {
                    "format": "jpeg",
                    "quality": 60,
                    "maxWidth": 1280,
                    "maxHeight": 900,
                    "everyNthFrame": 2,
                })

            try:
                # --- Step 1: Navigate ---
                self._log(f"Navigating to {self.job_url}...")
                page.goto(self.job_url, wait_until="domcontentloaded", timeout=30000)
                page.wait_for_load_state("networkidle", timeout=10000)
                time.sleep(2)
                self._log(f"Page loaded: {page.title()}")

                # --- Step 2: Check for pause signals (visible text only) ---
                pause = self.check_pause_signals(page)
                if pause:
                    self.pause_reason = pause
                    self._log(f"PAUSED: {pause}")
                    time.sleep(60)
                    return {"success": False, "log": self.log, "pause_reason": pause}

                # --- Step 3: Find and click Apply button ---
                self._log("Looking for Apply button...")
                apply_selectors = [
                    "a:has-text('Apply')",
                    "button:has-text('Apply')",
                    "a:has-text('Apply Now')",
                    "button:has-text('Apply Now')",
                    "a:has-text('Apply for this job')",
                    "[data-qa='btn-apply']",
                    ".application-button",
                    "#apply-button",
                    "a.postings-btn",
                ]
                clicked_apply = False
                for sel in apply_selectors:
                    try:
                        btn = page.query_selector(sel)
                        if btn and btn.is_visible():
                            btn.click()
                            self._log(f"Clicked: {sel}")
                            clicked_apply = True
                            page.wait_for_load_state("networkidle", timeout=10000)
                            time.sleep(3)
                            break
                    except Exception:
                        continue

                if not clicked_apply:
                    self._log("No Apply button found — assuming form is already visible")

                # --- Step 4-6: Perception-action loop for multi-page forms ---
                total_filled = 0
                total_fields = 0
                max_pages = 5

                for page_num in range(1, max_pages + 1):
                    self._log(f"\n--- Page {page_num} ---")

                    # 4. Extract visible form fields from live DOM
                    self._log("Scanning page for form fields...")
                    fields = self._extract_visible_fields(page)
                    self._log(f"Found {len(fields)} visible fields:")
                    for f in fields:
                        req = " *" if f["required"] else ""
                        self._log(f"  [{f['type']}] {f['label'] or f['name'] or f['placeholder'] or '(unlabeled)'}{req}")

                    if not fields:
                        self._log("No form fields found on this page.")
                        break

                    total_fields += len(fields)

                    # 5. Ask LLM to map profile data to fields
                    self._log("Asking LLM to map your profile to form fields...")
                    mappings = self._ask_llm_for_mapping(fields, profile)
                    self._log(f"LLM returned {len(mappings)} mappings")

                    # 6. Fill each field
                    self._log("Filling fields...")
                    page_filled = 0
                    covered_indices: set[int] = set()

                    for mapping in mappings:
                        idx = mapping.get("index", -1)
                        value = mapping.get("value", "")
                        action = mapping.get("action", "fill")

                        if idx < 0 or idx >= len(fields):
                            continue

                        field = fields[idx]
                        covered_indices.add(idx)

                        # File upload fields: handle directly regardless of action
                        if field.get("type") == "file":
                            if self._fill_field_by_selector(page, field, value, action,
                                                            resume_path=profile.get("resume_path", "")):
                                page_filled += 1
                                time.sleep(0.3)
                            continue

                        # Skip only explicit skip — don't drop on empty value
                        if action == "skip":
                            continue

                        if self._fill_field_by_selector(page, field, value, action,
                                                        resume_path=profile.get("resume_path", "")):
                            page_filled += 1
                            time.sleep(0.3)

                    # 6b. Second pass: answer any text/textarea fields the LLM missed
                    uncovered = [
                        (i, f) for i, f in enumerate(fields)
                        if i not in covered_indices
                        and f.get("type") not in ("file", "hidden", "submit", "button", "checkbox", "radio")
                        and (f.get("label") or f.get("placeholder") or f.get("name"))
                    ]
                    if uncovered:
                        self._log(f"Second pass: {len(uncovered)} uncovered field(s)...")
                        page_filled += self._fill_uncovered_fields(
                            page, uncovered, profile, resume_path=profile.get("resume_path", "")
                        )

                    total_filled += page_filled
                    self._log(f"Filled {page_filled}/{len(fields)} fields on page {page_num}")

                    # Check for user corrections before moving on
                    if self.get_correction:
                        correction = self.get_correction()
                        if correction:
                            self._log(f"User correction received: {correction}")

                    # Look for Next/Continue button
                    next_btn = None
                    next_selectors = [
                        "button:has-text('Next')",
                        "button:has-text('Continue')",
                        "button:has-text('Save & Continue')",
                        "input[value='Next']",
                        "button[type='submit']:has-text('Next')",
                    ]
                    for sel in next_selectors:
                        try:
                            btn = page.query_selector(sel)
                            if btn and btn.is_visible():
                                next_btn = btn
                                break
                        except Exception:
                            continue

                    if next_btn:
                        self._log("Clicking Next to go to next page...")
                        next_btn.click()
                        page.wait_for_load_state("networkidle", timeout=10000)
                        time.sleep(2)
                    else:
                        self._log("No Next button — this appears to be the last page.")
                        break

                # --- Done: keep browser open for review ---
                self._log(f"\nDone! Filled {total_filled}/{total_fields} fields total.")
                self._log("Browser will stay open for 45 seconds so you can review and submit manually.")
                time.sleep(45)

                return {
                    "success": True,
                    "log": self.log,
                    "pause_reason": None,
                    "fields_filled": total_filled,
                    "fields_total": total_fields,
                }

            except Exception as e:
                self._log(f"Error: {str(e)}")
                time.sleep(10)
                return {
                    "success": False,
                    "log": self.log,
                    "pause_reason": str(e),
                }
            finally:
                browser.close()
