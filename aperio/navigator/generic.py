import re

from aperio.navigator.base import ATSAdapter
from aperio.llm.client import LLMClient


class GenericAdapter(ATSAdapter):
    """Fallback ATS adapter that uses LLM-based field extraction.

    This adapter matches any URL and relies on the LLM to parse
    arbitrary application form HTML.  It serves as the default when
    no platform-specific adapter is available.
    """

    def detect(self, url: str) -> bool:
        return True  # fallback catches everything

    def extract_fields(self, dom: str) -> list[dict]:
        llm = LLMClient()
        prompt = (
            "Extract all form fields from this HTML. "
            "Return JSON array of objects with:\n"
            "- id: field id or name attribute\n"
            "- label: human-readable label text\n"
            "- type: text/email/tel/select/radio/checkbox/file/textarea\n"
            "- required: true/false\n\n"
            f"HTML (truncated):\n{dom[:6000]}"
        )
        return llm.complete_json(prompt)

    def get_page_type(self, dom: str) -> str:
        dom_lower = dom.lower()
        if "upload" in dom_lower or "attach" in dom_lower:
            return "upload"
        if "work history" in dom_lower or "employment" in dom_lower:
            return "work_history"
        if "education" in dom_lower or "degree" in dom_lower:
            return "education"
        if "review" in dom_lower and "submit" in dom_lower:
            return "review"
        return "basic_info"

    def get_next_action(self, dom: str) -> str | None:
        if re.search(r"(?i)(next|continue|save\s*&?\s*continue)", dom):
            return (
                "button[type=submit], "
                "button:has-text('Next'), "
                "button:has-text('Continue')"
            )
        return None
