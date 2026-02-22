"""Integration tests for the LangGraph pipeline.

Verifies that ``run_pipeline`` wires planner -> parallel_agents -> synthesis
correctly and produces a complete submission package.
"""

from unittest.mock import patch

from aperio.agents.graph import run_pipeline


# -- Fixtures / helpers -------------------------------------------------------

PROFILE = {"name": "Jane", "skills": ["Python"]}

LLM_PARSED_JD = {
    "title": "Engineer",
    "company": "Acme",
    "ats_type": "greenhouse",
    "must_have": ["Python"],
    "nice_to_have": [],
    "tasks": [],
    "open_questions": [],
}


def _patch_all():
    """Return a stack of patches that mock every external call in the pipeline."""
    return (
        patch("aperio.agents.planner.fetch_page"),
        patch("aperio.agents.planner.LLMClient"),
        patch("aperio.agents.resume.LLMClient"),
        patch("aperio.agents.cover_letter.LLMClient"),
        patch("aperio.agents.answer.LLMClient"),
    )


# -- Tests --------------------------------------------------------------------


def test_pipeline_returns_submission_package():
    """Happy path: full pipeline produces resume + cover letter in the package."""
    p_fetch, p_planner, p_resume, p_cover, p_answer = _patch_all()
    with p_fetch as mock_fetch, p_planner as P, p_resume as R, \
         p_cover as C, p_answer as A:
        mock_fetch.return_value = "<h1>Engineer at Acme</h1>"
        P.return_value.complete_json.return_value = LLM_PARSED_JD
        R.return_value.complete.return_value = "Tailored resume"
        C.return_value.complete.return_value = "Cover letter"
        A.return_value.complete_json.return_value = {}

        result = run_pipeline(
            job_url="https://greenhouse.io/jobs/123",
            profile=PROFILE,
            run_id="test-run",
        )

    assert "submission_package" in result
    assert result["submission_package"]["resume"] == "Tailored resume"
    assert result["submission_package"]["cover_letter"] == "Cover letter"


def test_pipeline_propagates_planner_error():
    """If the planner node raises, the error propagates out of run_pipeline."""
    with patch("aperio.agents.planner.fetch_page") as mock_fetch:
        mock_fetch.side_effect = ConnectionError("DNS resolution failed")
        try:
            run_pipeline(
                job_url="https://bad-url.test/jobs/0",
                profile=PROFILE,
                run_id="test-err",
            )
            assert False, "Expected ConnectionError to propagate"
        except ConnectionError:
            pass


def test_pipeline_with_no_open_questions():
    """When there are no open questions, ats_answers is empty in the package."""
    p_fetch, p_planner, p_resume, p_cover, p_answer = _patch_all()
    with p_fetch as mock_fetch, p_planner as P, p_resume as R, \
         p_cover as C, p_answer as A:
        mock_fetch.return_value = "<h1>Role</h1>"
        P.return_value.complete_json.return_value = {
            **LLM_PARSED_JD,
            "open_questions": [],
        }
        R.return_value.complete.return_value = "Resume text"
        C.return_value.complete.return_value = "Letter text"
        # Answer agent should short-circuit, but mock it anyway
        A.return_value.complete_json.return_value = {}

        result = run_pipeline(
            job_url="https://example.com/jobs/1",
            profile=PROFILE,
            run_id="test-noq",
        )

    assert result["submission_package"]["ats_answers"] == {}
    assert result["submission_package"]["resume"] == "Resume text"
