"""Planning Agent -- first node in the Aperio pipeline.

Scrapes a job posting URL, sends the HTML to an LLM for structured
extraction, and returns the parsed job description, ATS type, and
a list of application tasks for downstream agents.
"""

import httpx

from aperio.agents.state import AperioState
from aperio.llm.client import LLMClient


def fetch_page(url: str) -> str:
    """Fetch a URL and return its HTML body as a string."""
    resp = httpx.get(url, follow_redirects=True, timeout=30)
    resp.raise_for_status()
    return resp.text


def run_planner(state: AperioState) -> dict:
    """Analyse a job posting and produce structured output.

    Reads ``state["job_url"]``, fetches the page HTML, and asks the
    LLM to extract title, company, ATS type, required/preferred
    skills, application steps, and any open-ended questions.

    Returns a partial-state dict suitable for merging back into
    ``AperioState``.
    """
    llm = LLMClient()
    html = fetch_page(state["job_url"])

    prompt = f"""You are analyzing a job posting HTML to extract structured information.

HTML:
{html[:8000]}

Return JSON with these fields:
- title: job title (string)
- company: company name (string)
- ats_type: one of "workday", "greenhouse", "lever", "generic"
- must_have: list of required skills/qualifications
- nice_to_have: list of preferred skills
- tasks: list of application steps needed (e.g. fill_basic_info, upload_resume, answer_questions)
- open_questions: list of essay/open-ended questions found in the posting (empty list if none)
"""
    parsed = llm.complete_json(prompt)

    return {
        "jd_raw": html,
        "jd_parsed": {
            "title": parsed.get("title", ""),
            "company": parsed.get("company", ""),
            "must_have": parsed.get("must_have", []),
            "nice_to_have": parsed.get("nice_to_have", []),
            "open_questions": parsed.get("open_questions", []),
        },
        "ats_type": parsed.get("ats_type", "generic"),
        "planner_tasks": parsed.get("tasks", []),
    }
