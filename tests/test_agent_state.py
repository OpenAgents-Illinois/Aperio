from aperio.agents.state import AperioState, make_initial_state


def test_make_initial_state():
    state = make_initial_state(
        job_url="https://greenhouse.io/jobs/123",
        profile={"name": "Jane", "skills": ["Python"]},
        run_id="test-run-1",
    )
    assert state["job_url"] == "https://greenhouse.io/jobs/123"
    assert state["profile"]["name"] == "Jane"
    assert state["approved"] is False
    assert state["confidence_scores"] == {}
    assert state["error"] is None
    assert state["requires_human_input"] is False


def test_state_fields_are_mutable():
    state = make_initial_state("https://example.com", {}, "run-1")
    state["jd_raw"] = "Some HTML"
    state["confidence_scores"]["resume"] = 0.9
    assert state["jd_raw"] == "Some HTML"
    assert state["confidence_scores"]["resume"] == 0.9
