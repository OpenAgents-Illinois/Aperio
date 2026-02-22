from aperio.agents.state import make_initial_state
from aperio.agents.synthesis import run_synthesis_agent


def test_synthesis_flags_low_confidence():
    """Fields below block threshold trigger human input requirement."""
    state = make_initial_state("https://example.com", {"name": "Jane"}, "run-1")
    state["resume_tailored"] = "Great resume"
    state["cover_letter"] = "Great letter"
    state["ats_answers"] = {"Why us?": "Because..."}
    state["confidence_scores"] = {
        "resume_tailored": 0.9,
        "cover_letter": 0.3,
        "Why us?": 0.2,
    }

    result = run_synthesis_agent(state)
    assert result["requires_human_input"] is True
    assert "Why us?" in result["low_confidence_fields"]
    assert "cover_letter" in result["low_confidence_fields"]


def test_synthesis_passes_high_confidence():
    """All scores above thresholds yield a clean submission package."""
    state = make_initial_state("https://example.com", {"name": "Jane"}, "run-1")
    state["resume_tailored"] = "Great resume"
    state["cover_letter"] = "Great letter"
    state["ats_answers"] = {}
    state["confidence_scores"] = {"resume_tailored": 0.9, "cover_letter": 0.85}

    result = run_synthesis_agent(state)
    assert result["requires_human_input"] is False
    assert result["low_confidence_fields"] == []
    assert result["submission_package"]["resume"] == "Great resume"
    assert result["submission_package"]["cover_letter"] == "Great letter"
    assert result["submission_package"]["ats_answers"] == {}
    assert result["submission_package"]["profile_snapshot"] == {"name": "Jane"}


def test_synthesis_empty_confidence_scores():
    """No confidence scores means nothing to flag -- passes cleanly."""
    state = make_initial_state("https://example.com", {"name": "Jane"}, "run-1")
    state["resume_tailored"] = "Resume"
    state["cover_letter"] = "Letter"
    state["confidence_scores"] = {}

    result = run_synthesis_agent(state)
    assert result["requires_human_input"] is False
    assert result["low_confidence_fields"] == []
    assert result["submission_package"]["resume"] == "Resume"


def test_synthesis_scores_at_exact_thresholds():
    """Scores exactly at the warn/block thresholds are NOT flagged."""
    state = make_initial_state("https://example.com", {}, "run-1")
    state["resume_tailored"] = "Resume"
    state["cover_letter"] = "Letter"
    # 0.75 is the warn threshold, 0.40 is the block threshold
    state["confidence_scores"] = {
        "resume_tailored": 0.75,
        "cover_letter": 0.40,
    }

    result = run_synthesis_agent(state)
    # At the threshold means NOT below it, so no flags
    assert result["requires_human_input"] is False
    assert "resume_tailored" not in result["low_confidence_fields"]
    assert "cover_letter" in result["low_confidence_fields"]


def test_synthesis_warn_but_no_block():
    """Score below warn but above block flags the field without blocking."""
    state = make_initial_state("https://example.com", {}, "run-1")
    state["resume_tailored"] = "Resume"
    state["confidence_scores"] = {
        "resume_tailored": 0.5,  # below 0.75 warn, above 0.40 block
    }

    result = run_synthesis_agent(state)
    assert "resume_tailored" in result["low_confidence_fields"]
    assert result["requires_human_input"] is False
