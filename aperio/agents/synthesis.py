"""Synthesis agent -- assembles all outputs and applies confidence gating.

This is a deterministic node (no LLM calls).  It inspects the
``confidence_scores`` dict produced by upstream agents, flags any fields
below the *warn* threshold, and blocks submission (``requires_human_input``)
when any score falls below the *block* threshold.

The assembled ``submission_package`` bundles the resume, cover letter,
ATS answers, and a snapshot of the user profile so downstream nodes
(Human Gate, Submitter) have everything in one place.
"""

from aperio.agents.state import AperioState
from aperio.config import settings


def run_synthesis_agent(state: AperioState) -> dict:
    """Build a submission package and apply confidence gating.

    Parameters
    ----------
    state : AperioState
        The shared pipeline state.  Expected keys:
        ``confidence_scores``, ``resume_tailored``, ``cover_letter``,
        ``ats_answers``, ``profile``.

    Returns
    -------
    dict
        Keys: ``submission_package``, ``low_confidence_fields``,
        ``requires_human_input``.
    """
    scores = state.get("confidence_scores", {})

    low_confidence_fields = [
        field
        for field, score in scores.items()
        if score < settings.confidence_threshold_warn
    ]

    requires_human_input = any(
        score < settings.confidence_threshold_block
        for score in scores.values()
    )

    submission_package = {
        "resume": state.get("resume_tailored", ""),
        "cover_letter": state.get("cover_letter", ""),
        "ats_answers": state.get("ats_answers", {}),
        "profile_snapshot": state.get("profile", {}),
    }

    return {
        "submission_package": submission_package,
        "low_confidence_fields": low_confidence_fields,
        "requires_human_input": requires_human_input,
    }
