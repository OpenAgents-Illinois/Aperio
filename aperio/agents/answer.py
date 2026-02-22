"""ATS open-question answering agent.

Takes the candidate profile and any open questions from the parsed job
description, then asks the LLM to answer each question.  Returns a
partial state update with the answers and per-question confidence scores.
When there are no open questions, short-circuits immediately.
"""

from aperio.agents.state import AperioState
from aperio.llm.client import LLMClient


def run_answer_agent(state: AperioState) -> dict:
    """Answer open application questions for the candidate."""
    jd = state.get("jd_parsed", {})
    profile = state["profile"]
    questions = jd.get("open_questions", [])

    if not questions:
        return {
            "ats_answers": {},
            "confidence_scores": state.get("confidence_scores", {}),
        }

    llm = LLMClient()

    prompt = (
        "Answer these job application questions for the candidate.\n"
        f"Candidate: {profile.get('name')}\n"
        f"Experience: {profile.get('experience_json', [])[:2]}\n"
        f"Questions: {questions}\n\n"
        "Return JSON where each key is the question and each value is:\n"
        '{"value": "your answer", "confidence": 0.0-1.0}'
    )

    raw = llm.complete_json(prompt)
    answers = {q: raw[q]["value"] for q in raw}
    scores = {q: raw[q]["confidence"] for q in raw}

    return {
        "ats_answers": answers,
        "confidence_scores": {**state.get("confidence_scores", {}), **scores},
    }
