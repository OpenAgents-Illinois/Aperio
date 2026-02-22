"""LangGraph shared state definition for the Aperio agent pipeline.

AperioState is the TypedDict that flows through every node in the graph.
Each agent reads what it needs and writes its outputs back into the dict.
``make_initial_state`` constructs a safe starting state with sensible
defaults so downstream nodes can always assume the keys exist.
"""

from typing import Optional, TypedDict


class AperioState(TypedDict, total=False):
    """Shared state flowing through the LangGraph agent pipeline."""

    # ── Input ────────────────────────────────────────────────────────
    job_url: str
    profile: dict
    run_id: str

    # ── Planner output ───────────────────────────────────────────────
    jd_raw: str
    jd_parsed: dict
    ats_type: str
    planner_tasks: list[str]

    # ── Job Researcher output ────────────────────────────────────────
    ats_fields: list[dict]
    company_research: dict

    # ── Parallel agent outputs ───────────────────────────────────────
    resume_tailored: str
    cover_letter: str
    ats_answers: dict

    # ── Synthesis output ─────────────────────────────────────────────
    submission_package: dict
    confidence_scores: dict
    low_confidence_fields: list[str]
    requires_human_input: bool

    # ── Human gate ───────────────────────────────────────────────────
    human_overrides: dict
    approved: bool

    # ── Meta ─────────────────────────────────────────────────────────
    error: Optional[str]


def make_initial_state(
    job_url: str,
    profile: dict,
    run_id: str,
) -> AperioState:
    """Create a fully-initialised AperioState with safe defaults.

    Every key in the TypedDict is populated so that downstream nodes
    never need to guard against missing keys.
    """
    return AperioState(
        # Input
        job_url=job_url,
        profile=profile,
        run_id=run_id,
        # Planner
        jd_raw="",
        jd_parsed={},
        ats_type="generic",
        planner_tasks=[],
        # Job Researcher
        ats_fields=[],
        company_research={},
        # Parallel agents
        resume_tailored="",
        cover_letter="",
        ats_answers={},
        # Synthesis
        submission_package={},
        confidence_scores={},
        low_confidence_fields=[],
        requires_human_input=False,
        # Human gate
        human_overrides={},
        approved=False,
        # Meta
        error=None,
    )
