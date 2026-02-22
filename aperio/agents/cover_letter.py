"""Cover letter generation agent.

Takes the candidate profile, parsed job description, and company research
from AperioState, then asks the LLM to write a targeted cover letter.
Returns a partial state update with the letter text and confidence score.
"""

from aperio.agents.state import AperioState
from aperio.llm.client import LLMClient


def run_cover_letter_agent(state: AperioState) -> dict:
    """Generate a targeted cover letter for the application."""
    llm = LLMClient()
    profile = state["profile"]
    jd = state.get("jd_parsed", {})
    company = state.get("company_research", {})

    prompt = (
        "Write a targeted cover letter.\n"
        f"Candidate: {profile.get('name')}\n"
        f"Experience: {profile.get('experience_json', [])[:2]}\n"
        f"Skills: {profile.get('skills', [])}\n"
        f"Role: {jd.get('title', 'the role')} at {jd.get('company', 'the company')}\n"
        f"Requirements: {jd.get('must_have', [])}\n"
        f"Company info: {company.get('about', '')}\n\n"
        "Write a 3-paragraph cover letter. Be specific, not generic."
    )

    letter = llm.complete(prompt)
    confidence = 0.80 if letter else 0.2

    return {
        "cover_letter": letter,
        "confidence_scores": {
            **state.get("confidence_scores", {}),
            "cover_letter": confidence,
        },
    }
