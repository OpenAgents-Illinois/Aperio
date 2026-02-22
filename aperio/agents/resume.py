"""Resume tailoring agent.

Takes the candidate profile and parsed job description from AperioState,
then asks the LLM to rewrite experience bullets to highlight relevant
skills.  Returns a partial state update with the tailored resume text
and an updated confidence score.
"""

from aperio.agents.state import AperioState
from aperio.llm.client import LLMClient


def run_resume_agent(state: AperioState) -> dict:
    """Tailor the candidate's resume to the target job description."""
    llm = LLMClient()
    profile = state["profile"]
    jd = state.get("jd_parsed", {})

    prompt = (
        "Tailor this candidate's resume for the job description.\n\n"
        f"Profile experience: {profile.get('experience_json', [])}\n"
        f"Skills: {profile.get('skills', [])}\n"
        f"Job must-haves: {jd.get('must_have', [])}\n"
        f"Job nice-to-haves: {jd.get('nice_to_have', [])}\n\n"
        "Rewrite the experience bullets to highlight relevant skills. "
        "Return the full tailored resume text."
    )

    tailored = llm.complete(prompt)
    confidence = 0.85 if tailored else 0.3

    return {
        "resume_tailored": tailored,
        "confidence_scores": {
            **state.get("confidence_scores", {}),
            "resume_tailored": confidence,
        },
    }
