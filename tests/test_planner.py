from unittest.mock import patch

from aperio.agents.state import make_initial_state
from aperio.agents.planner import run_planner

JD_HTML = "<h1>Software Engineer</h1><p>Must have Python, SQL. Nice to have: Go.</p>"


def test_planner_parses_jd():
    """Happy path: planner fetches HTML, calls LLM, returns structured output."""
    state = make_initial_state("https://greenhouse.io/jobs/123", {}, "run-1")
    with patch("aperio.agents.planner.fetch_page") as mock_fetch, \
         patch("aperio.agents.planner.LLMClient") as MockLLM:
        mock_fetch.return_value = JD_HTML
        MockLLM.return_value.complete_json.return_value = {
            "title": "Software Engineer",
            "company": "Acme",
            "ats_type": "greenhouse",
            "must_have": ["Python", "SQL"],
            "nice_to_have": ["Go"],
            "tasks": ["fill_basic_info", "upload_resume", "answer_questions"],
            "open_questions": [],
        }
        result = run_planner(state)

    assert result["ats_type"] == "greenhouse"
    assert "Python" in result["jd_parsed"]["must_have"]
    assert len(result["planner_tasks"]) > 0
    assert result["jd_raw"] == JD_HTML


def test_planner_defaults_on_missing_fields():
    """LLM returns partial JSON -- planner fills safe defaults."""
    state = make_initial_state("https://lever.co/jobs/456", {}, "run-2")
    with patch("aperio.agents.planner.fetch_page") as mock_fetch, \
         patch("aperio.agents.planner.LLMClient") as MockLLM:
        mock_fetch.return_value = "<html><body>Sparse posting</body></html>"
        MockLLM.return_value.complete_json.return_value = {
            "title": "Analyst",
        }
        result = run_planner(state)

    assert result["ats_type"] == "generic"
    assert result["jd_parsed"]["title"] == "Analyst"
    assert result["jd_parsed"]["must_have"] == []
    assert result["jd_parsed"]["nice_to_have"] == []
    assert result["jd_parsed"]["open_questions"] == []
    assert result["planner_tasks"] == []


def test_planner_propagates_fetch_error():
    """Network error from fetch_page bubbles up as-is."""
    state = make_initial_state("https://bad-url.test/jobs/0", {}, "run-3")
    with patch("aperio.agents.planner.fetch_page") as mock_fetch:
        mock_fetch.side_effect = ConnectionError("DNS resolution failed")
        try:
            run_planner(state)
            assert False, "Expected ConnectionError to propagate"
        except ConnectionError:
            pass
