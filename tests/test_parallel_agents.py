from unittest.mock import patch
from aperio.agents.state import make_initial_state
from aperio.agents.resume import run_resume_agent
from aperio.agents.cover_letter import run_cover_letter_agent
from aperio.agents.answer import run_answer_agent

PROFILE = {
    "name": "Jane Doe",
    "experience_json": [{"title": "Engineer", "company": "Acme", "bullets": ["Built APIs"]}],
    "skills": ["Python", "SQL"],
}
JD = {"must_have": ["Python"], "nice_to_have": ["Go"], "open_questions": ["Why us?"]}


def _state():
    s = make_initial_state("https://example.com", PROFILE, "run-1")
    s["jd_parsed"] = JD
    s["company_research"] = {"about": "We build cool things."}
    return s


def test_resume_agent():
    with patch("aperio.agents.resume.LLMClient") as MockLLM:
        MockLLM.return_value.complete.return_value = "Tailored resume text"
        result = run_resume_agent(_state())
    assert "resume_tailored" in result
    assert result["confidence_scores"]["resume_tailored"] > 0


def test_cover_letter_agent():
    with patch("aperio.agents.cover_letter.LLMClient") as MockLLM:
        MockLLM.return_value.complete.return_value = "Dear Hiring Manager..."
        result = run_cover_letter_agent(_state())
    assert len(result["cover_letter"]) > 0


def test_answer_agent():
    with patch("aperio.agents.answer.LLMClient") as MockLLM:
        MockLLM.return_value.complete_json.return_value = {
            "Why us?": {"value": "Because...", "confidence": 0.85}
        }
        result = run_answer_agent(_state())
    assert "Why us?" in result["ats_answers"]


def test_answer_agent_no_questions():
    s = _state()
    s["jd_parsed"] = {"must_have": [], "nice_to_have": [], "open_questions": []}
    result = run_answer_agent(s)
    assert result["ats_answers"] == {}
