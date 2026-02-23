from __future__ import annotations

import json
import os
import time

from browserbase import Browserbase
from playwright.sync_api import sync_playwright
from stagehand import Stagehand

from aperio.config import settings

PAUSE_SIGNALS = [
    "verify you are human",
    "please verify you're not a robot",
    "complete the security check",
    "two-factor authentication required",
    "enter your verification code",
]


class NavigatorRunner:
    """Cloud browser navigator using Stagehand AI on BrowserBase.

    Stagehand handles form detection, field mapping, and filling through
    natural language instructions.  BrowserBase provides the cloud browser
    and Live View iframe for user interaction.
    """

    def __init__(
        self,
        submission_package: dict,
        confidence_scores: dict,
        job_url: str,
        on_live_url: callable | None = None,
        on_log: callable | None = None,
        get_correction: callable | None = None,
    ) -> None:
        self.package = submission_package
        self.scores = confidence_scores
        self.job_url = job_url
        self.pause_reason: str | None = None
        self.log: list[str] = []
        self.on_live_url = on_live_url
        self.on_log = on_log
        self.get_correction = get_correction

    def _log(self, msg: str) -> None:
        """Append to internal log and forward to on_log callback if set."""
        self.log.append(msg)
        if self.on_log:
            self.on_log(msg)

    def run(self, profile: dict, headless: bool = False) -> dict:
        """Run navigator synchronously (called from background thread).

        1. Create BrowserBase session and send Live View URL to frontend
        2. Start Stagehand session on same BrowserBase browser
        3. Navigate to job URL and click Apply
        4. Use Stagehand execute() to fill the entire form via AI agent
        5. Handle resume upload separately if needed
        6. Keep session alive for user review
        """
        self.log = []
        self._log("Creating cloud browser session...")

        # Create BrowserBase session and get live view URL
        bb = Browserbase(api_key=settings.browserbase_api_key)
        bb_session = bb.sessions.create(project_id=settings.browserbase_project_id)

        debug_info = bb.sessions.debug(bb_session.id)
        live_url = debug_info.debugger_fullscreen_url

        if self.on_live_url:
            self.on_live_url(live_url)
        self._log("Live view ready")

        # Create Stagehand client and start session on same BrowserBase browser
        stagehand = Stagehand(
            browserbase_api_key=settings.browserbase_api_key,
            browserbase_project_id=settings.browserbase_project_id,
            model_api_key=settings.openai_api_key,
        )
        session = stagehand.sessions.start(
            model_name=f"openai/{settings.llm_model}",
            browserbase_session_id=bb_session.id,
        )
        session_id = session.data.session_id

        try:
            # Navigate to job URL
            self._log(f"Navigating to {self.job_url}...")
            stagehand.sessions.navigate(session_id, url=self.job_url)

            # Step 1: Look for Application/Apply tab in the page nav.
            # Stagehand act() must always perform an action — "do nothing" is
            # not a valid response and causes a 422 schema error. Wrap in
            # try/except so a 422 (meaning "nothing to click") is swallowed.
            self._log("Scanning for Application tab in page navigation...")
            try:
                stagehand.sessions.act(
                    session_id,
                    input="Click the tab or link labeled 'Application', "
                          "'Apply', or 'Apply Now' in the page navigation bar. "
                          "This is found in Ashby ATS job pages as a nav tab "
                          "like: Job Details | Application.",
                )
                self._log("Clicked Application tab")
            except Exception as e:
                # 422 = LLM decided no action was needed (tab not found or
                # already on the form). Any other error is also non-fatal here.
                self._log(f"No Application tab found ({str(e)[:60]}), continuing")

            # Step 2: Observe (don't click) the Apply button
            self._log("Scanning for Apply button (observe only)...")
            try:
                observe_result = stagehand.sessions.observe(
                    session_id,
                    instruction="Find the Apply button, Apply Now link, Start "
                                "Application button, or any button/link that "
                                "leads to the job application form. Do NOT "
                                "click it — just identify it.",
                )
                if observe_result and observe_result.data:
                    self._log("Apply button found — you can click it when ready")
                else:
                    self._log("No Apply button detected — form may already be visible")
            except Exception as e:
                self._log(f"Apply button scan: {str(e)[:60]}")

            # Step 3: Analyze form fields visible on this page
            self._log("Analyzing application form fields...")
            try:
                extract_result = stagehand.sessions.extract(
                    session_id,
                    instruction="List every visible form field on this page. "
                                "For each field, return: the label text, "
                                "the field type (text, email, phone, file, "
                                "select, textarea, checkbox, radio), and "
                                "whether it is required.",
                    schema={
                        "type": "object",
                        "properties": {
                            "fields": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "label": {"type": "string"},
                                        "field_type": {"type": "string"},
                                        "required": {"type": "boolean"},
                                    },
                                },
                            },
                        },
                    },
                )
                form_fields = []
                if extract_result and extract_result.data:
                    form_fields = extract_result.data.get("fields", [])

                if form_fields:
                    self._log(f"Found {len(form_fields)} form fields:")
                    for f in form_fields:
                        req = " *" if f.get("required") else ""
                        self._log(f"  [{f.get('field_type', '?')}] {f.get('label', '(unlabeled)')}{req}")

                    # Categorize fields into fillable vs missing
                    profile_data = {
                        "name": profile.get("name"),
                        "email": profile.get("email"),
                        "phone": profile.get("phone"),
                        "location": profile.get("location"),
                        "linkedin": profile.get("linkedin_url"),
                        "resume": profile.get("resume_path"),
                        "skills": profile.get("skills"),
                        "experience": profile.get("experience_json"),
                        "education": profile.get("education_json"),
                        "cover_letter": self.package.get("cover_letter"),
                    }

                    label_to_profile = {
                        "name": "name", "full name": "name", "first name": "name",
                        "last name": "name",
                        "email": "email", "e-mail": "email",
                        "phone": "phone", "telephone": "phone", "mobile": "phone",
                        "location": "location", "city": "location", "address": "location",
                        "linkedin": "linkedin", "linkedin url": "linkedin",
                        "resume": "resume", "cv": "resume",
                        "cover letter": "cover_letter",
                        "skills": "skills",
                        "experience": "experience", "work experience": "experience",
                        "education": "education", "school": "education",
                        "university": "education", "degree": "education",
                    }

                    will_fill = []
                    needs_user = []
                    for f in form_fields:
                        label = f.get("label") or "(unlabeled)"
                        label_lower = label.lower().strip()
                        matched = False
                        for keyword, profile_key in label_to_profile.items():
                            if keyword in label_lower:
                                if profile_data.get(profile_key):
                                    will_fill.append(label)
                                else:
                                    needs_user.append(f"{label} (missing '{profile_key}' in profile)")
                                matched = True
                                break
                        if not matched:
                            # Unknown field — agent will attempt with best guess
                            will_fill.append(f"{label} (best guess)")

                    self._log("")
                    if will_fill:
                        self._log(f"Will auto-fill {len(will_fill)} fields:")
                        for f in will_fill:
                            self._log(f"  + {f}")
                    if needs_user:
                        self._log("")
                        self._log(f"NEEDS YOUR INPUT — {len(needs_user)} fields:")
                        for f in needs_user:
                            self._log(f"  ! {f}")
                    self._log("")
                else:
                    self._log("No form fields found yet (fields may appear after clicking Apply)")
            except Exception as e:
                self._log(f"Form analysis skipped ({str(e)[:80]})")

            # Step 4: Fill the fields we can using Stagehand agent
            skills = profile.get("skills", "")
            if isinstance(skills, list):
                skills = ", ".join(skills)

            experience = profile.get("experience_json", "")
            if isinstance(experience, (dict, list)):
                experience = json.dumps(experience)

            education = profile.get("education_json", "")
            if isinstance(education, (dict, list)):
                education = json.dumps(education)

            additional_info = profile.get("additional_info", "")

            resume_text = (self.package.get("resume", "") or "")[:800]
            cover_letter = (self.package.get("cover_letter", "") or "")[:800]
            resume_path = profile.get("resume_path", "")

            prefs = profile.get("preferences_json") or {}
            salary = prefs.get("salary", "")
            remote_type = prefs.get("remote_type", "")

            salary_rule = (
                f"- For salary/compensation questions, say \"{salary}\"."
                if salary
                else "- For salary/compensation questions, say \"Open to discussion\"."
            )
            remote_rule = (
                f"- For work location/remote preference questions, say \"{remote_type}\"."
                if remote_type
                else ""
            )
            linkedin_rule = (
                f"- For \"How did you hear about us\" type questions, say \"{profile.get('linkedin_url', 'LinkedIn')}\"."
                if profile.get("linkedin_url")
                else "- For \"How did you hear about us\" type questions, say \"LinkedIn\"."
            )

            additional_context_block = ""
            if additional_info:
                additional_context_block = f"""
ADDITIONAL CONTEXT FROM CANDIDATE:
{additional_info}

"""

            instruction = f"""Fill out all visible form fields on this page with the candidate's information.
{additional_context_block}CANDIDATE INFORMATION:
- Full Name: {profile.get('name', 'N/A')}
- Email: {profile.get('email', 'N/A')}
- Phone: {profile.get('phone', 'N/A')}
- Location: {profile.get('location', 'N/A')}
- LinkedIn: {profile.get('linkedin_url', 'N/A')}
- Skills: {skills or 'N/A'}
- Experience: {(str(experience) or 'N/A')[:400]}
- Education: {(str(education) or 'N/A')[:200]}
- Desired Salary: {salary or 'N/A'}
- Work Preference: {remote_type or 'N/A'}

RULES:
- Fill every visible text field and textarea you can. For open-ended questions, use the candidate's additional context and background to write 2-4 sentences.
- For dropdown/select fields, pick the closest matching option.
{linkedin_rule}
{salary_rule}
{remote_rule}
- For work authorization questions, answer "Yes".
- For checkboxes about terms/conditions, check them. Skip EEO/demographic checkboxes.
- Skip file upload fields and radio buttons.
- If a field already has a value filled in, do not overwrite it.
- Do NOT click Apply, Submit, or any navigation buttons. Only fill form fields.

RESUME SUMMARY:
{resume_text}

COVER LETTER:
{cover_letter}"""

            self._log("Filling visible form fields...")
            result = stagehand.sessions.execute(
                session_id,
                execute_options={
                    "instruction": instruction,
                    "max_steps": 40,
                },
                agent_config={"model": f"openai/{settings.llm_model}"},
                timeout=300.0,
            )

            success = result.data.result.success if result.data else False
            message = result.data.result.message if result.data else "Unknown"
            self._log(f"Agent result: success={success}, message={message}")

            # Handle resume upload via Playwright CDP (Stagehand act() can't
            # access local files on the remote BrowserBase browser).
            if resume_path and os.path.isfile(resume_path):
                self._log("Uploading resume via Playwright CDP...")
                try:
                    cdp_url = (
                        f"wss://connect.browserbase.com"
                        f"?apiKey={settings.browserbase_api_key}"
                        f"&sessionId={bb_session.id}"
                    )
                    with sync_playwright() as p:
                        browser = p.chromium.connect_over_cdp(cdp_url)
                        page = browser.contexts[0].pages[0]
                        file_input = page.query_selector('input[type="file"]')
                        if file_input:
                            file_input.set_input_files(resume_path)
                            self._log("Resume uploaded successfully")
                        else:
                            self._log("No file upload field found on page")
                        browser.close()
                except Exception as e:
                    self._log(f"Resume upload failed: {str(e)[:80]}")

            # Keep session alive — user clicks Apply when ready
            self._log("")
            self._log("Form fields filled. Review the form, fill any missing fields,")
            self._log("then click Apply/Submit when you are ready.")
            time.sleep(300)  # 5 minutes for user to review and submit

            return {
                "success": success,
                "log": self.log,
                "pause_reason": None,
            }

        except Exception as e:
            self._log(f"Error: {str(e)}")
            return {"success": False, "log": self.log, "pause_reason": str(e)}
        finally:
            try:
                stagehand.sessions.end(session_id)
            except Exception:
                pass
