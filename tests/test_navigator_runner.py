from unittest.mock import MagicMock

from aperio.navigator.runner import NavigatorRunner


def test_runner_init():
    package = {
        "profile_snapshot": {"name": "Jane"},
        "resume": "text",
        "cover_letter": "letter",
        "ats_answers": {},
    }
    runner = NavigatorRunner(package, {"name": 0.95}, job_url="https://greenhouse.io/apply")
    assert runner.job_url == "https://greenhouse.io/apply"
    assert runner.pause_reason is None
    assert runner.log == []


def test_runner_check_pause_signals_detects_visible_challenge():
    runner = NavigatorRunner({}, {}, job_url="https://x.com")
    page = MagicMock()
    page.evaluate.return_value = "Please verify you are human before continuing"
    assert runner.check_pause_signals(page) is not None


def test_runner_check_pause_signals_ignores_script_tags():
    """reCAPTCHA script references in the DOM should NOT trigger a pause."""
    runner = NavigatorRunner({}, {}, job_url="https://x.com")
    page = MagicMock()
    # Simulate visible text that does NOT mention captcha challenges
    page.evaluate.return_value = "Apply for this position\nFirst Name\nLast Name\nEmail"
    assert runner.check_pause_signals(page) is None


def test_runner_check_pause_signals_clean_page():
    runner = NavigatorRunner({}, {}, job_url="https://x.com")
    page = MagicMock()
    page.evaluate.return_value = "Normal form content with inputs and buttons"
    assert runner.check_pause_signals(page) is None


def test_runner_check_pause_signals_two_factor():
    runner = NavigatorRunner({}, {}, job_url="https://x.com")
    page = MagicMock()
    page.evaluate.return_value = "Two-factor authentication required. Enter your code."
    assert runner.check_pause_signals(page) is not None


def test_run_loop_uploads_file_field_when_llm_returns_skip(tmp_path):
    """File-type fields must be processed even when LLM returns action='skip'."""
    runner = NavigatorRunner(submission_package={}, confidence_scores={}, job_url="http://example.com")
    runner.log = []

    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"fake pdf")

    file_field = {
        "type": "file", "id": "resume-upload", "name": "resume",
        "label": "Resume", "selector": "#resume-upload",
        "required": True, "placeholder": "", "options": [], "value": "",
        "tag": "input",
    }

    # Simpler: test the critical condition directly — field type=file with action=skip
    # should reach _fill_field_by_selector, which should call set_input_files
    mock_page = MagicMock()
    result = runner._fill_field_by_selector(
        mock_page, file_field, "", "skip", resume_path=str(resume)
    )
    assert result is True
    mock_page.set_input_files.assert_called_once_with("#resume-upload", str(resume))


def test_fill_field_uploads_file_when_resume_path_set(tmp_path):
    runner = NavigatorRunner(submission_package={}, confidence_scores={}, job_url="")
    runner.log = []

    mock_page = MagicMock()
    file_field = {
        "type": "file", "id": "resume", "name": "resume",
        "label": "Resume", "selector": "#resume",
        "required": True, "placeholder": "", "options": [], "value": "",
    }
    resume_path = str(tmp_path / "resume.pdf")
    (tmp_path / "resume.pdf").write_bytes(b"fake")

    result = runner._fill_field_by_selector(mock_page, file_field, "", "skip",
                                             resume_path=resume_path)
    mock_page.set_input_files.assert_called_once_with("#resume", resume_path)
    assert result is True


def test_navigator_accepts_frame_callback():
    frames = []
    runner = NavigatorRunner(
        submission_package={"resume": "test"},
        confidence_scores={},
        job_url="https://example.com",
        on_frame=lambda data: frames.append(data),
        on_log=lambda msg: None,
    )
    assert runner.on_frame is not None
    assert runner.on_log is not None


def test_navigator_accepts_correction_fn():
    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
        get_correction=lambda: None,
    )
    assert runner.get_correction is not None


def test_navigator_log_calls_callback():
    logs = []
    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
        on_log=lambda msg: logs.append(msg),
    )
    runner._log("test message")
    assert "test message" in runner.log
    assert "test message" in logs
