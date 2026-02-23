"""Tests for NavigatorRunner (Stagehand + BrowserBase)."""

from unittest.mock import MagicMock, patch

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


def test_navigator_accepts_live_url_callback():
    urls = []
    runner = NavigatorRunner(
        submission_package={"resume": "test"},
        confidence_scores={},
        job_url="https://example.com",
        on_live_url=lambda url: urls.append(url),
        on_log=lambda msg: None,
    )
    assert runner.on_live_url is not None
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


def test_navigator_log_works_without_callback():
    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
    )
    runner._log("hello")
    assert runner.log == ["hello"]


@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_creates_browserbase_session_and_sends_live_url(
    MockBrowserbase, MockStagehand
):
    """run() should create a BrowserBase session, fetch the live view URL,
    and call on_live_url with it."""
    # BrowserBase mocks
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-session-123"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.browserbase.com/view/123"
    mock_bb.sessions.debug.return_value = mock_debug

    # Stagehand mocks
    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start_resp = MagicMock()
    mock_start_resp.data.session_id = "sh-session-456"
    mock_sh.sessions.start.return_value = mock_start_resp

    # execute result
    mock_exec_result = MagicMock()
    mock_exec_result.data.result.success = True
    mock_exec_result.data.result.message = "Form filled"
    mock_sh.sessions.execute.return_value = mock_exec_result

    live_urls = []
    runner = NavigatorRunner(
        submission_package={"resume": "test resume"},
        confidence_scores={},
        job_url="https://example.com/jobs/1",
        on_live_url=lambda u: live_urls.append(u),
        on_log=lambda msg: None,
    )

    with patch("aperio.navigator.runner.time") as mock_time:
        mock_time.sleep = MagicMock()  # skip the 120s sleep
        result = runner.run(profile={"name": "Jane", "email": "j@e.com"})

    # Verify BrowserBase calls
    mock_bb.sessions.create.assert_called_once()
    mock_bb.sessions.debug.assert_called_once_with("bb-session-123")

    # Verify live URL was sent
    assert live_urls == ["https://live.browserbase.com/view/123"]

    # Verify Stagehand session was started on same BrowserBase session
    mock_sh.sessions.start.assert_called_once()
    start_kwargs = mock_sh.sessions.start.call_args
    assert start_kwargs.kwargs["browserbase_session_id"] == "bb-session-123"

    # Verify navigate was called with job URL
    mock_sh.sessions.navigate.assert_called_once_with(
        "sh-session-456", url="https://example.com/jobs/1"
    )

    # Verify act was called (Apply button)
    mock_sh.sessions.act.assert_called()

    # Verify execute was called
    mock_sh.sessions.execute.assert_called_once()

    # Verify session was ended
    mock_sh.sessions.end.assert_called_once_with("sh-session-456")

    # Verify result
    assert result["success"] is True
    assert result["pause_reason"] is None


@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_handles_exception_gracefully(MockBrowserbase, MockStagehand):
    """If Stagehand throws, run() should catch and return error."""
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-1"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.bb.com/1"
    mock_bb.sessions.debug.return_value = mock_debug

    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start = MagicMock()
    mock_start.data.session_id = "sh-1"
    mock_sh.sessions.start.return_value = mock_start
    mock_sh.sessions.navigate.side_effect = RuntimeError("Connection lost")

    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
    )
    result = runner.run(profile={"name": "Test"})

    assert result["success"] is False
    assert "Connection lost" in result["pause_reason"]
    # Session should still be cleaned up
    mock_sh.sessions.end.assert_called_once_with("sh-1")


@patch("aperio.navigator.runner.sync_playwright")
@patch("aperio.navigator.runner.os.path.isfile", return_value=True)
@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_attempts_resume_upload_when_path_set(
    MockBrowserbase, MockStagehand, mock_isfile, mock_sync_pw
):
    """When profile has resume_path, Playwright CDP uploads the file."""
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-1"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.bb.com/1"
    mock_bb.sessions.debug.return_value = mock_debug

    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start = MagicMock()
    mock_start.data.session_id = "sh-1"
    mock_sh.sessions.start.return_value = mock_start
    mock_exec = MagicMock()
    mock_exec.data.result.success = True
    mock_exec.data.result.message = "Done"
    mock_sh.sessions.execute.return_value = mock_exec

    # Playwright CDP mocks
    mock_pw_instance = MagicMock()
    mock_sync_pw.return_value.__enter__ = MagicMock(return_value=mock_pw_instance)
    mock_sync_pw.return_value.__exit__ = MagicMock(return_value=False)
    mock_browser = MagicMock()
    mock_pw_instance.chromium.connect_over_cdp.return_value = mock_browser
    mock_page = MagicMock()
    mock_browser.contexts.__getitem__.return_value.pages.__getitem__.return_value = mock_page
    mock_file_input = MagicMock()
    mock_page.query_selector.return_value = mock_file_input

    runner = NavigatorRunner(
        submission_package={"resume": "text"},
        confidence_scores={},
        job_url="https://example.com",
    )

    with patch("aperio.navigator.runner.time") as mock_time:
        mock_time.sleep = MagicMock()
        result = runner.run(profile={
            "name": "Jane",
            "resume_path": "/tmp/resume.pdf",
        })

    # Playwright connected via CDP and uploaded the file
    mock_pw_instance.chromium.connect_over_cdp.assert_called_once()
    mock_page.query_selector.assert_called_once_with('input[type="file"]')
    mock_file_input.set_input_files.assert_called_once_with("/tmp/resume.pdf")
    assert result["success"] is True


@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_skips_resume_upload_when_no_path(MockBrowserbase, MockStagehand):
    """When profile has no resume_path, no Playwright CDP connection is made."""
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-1"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.bb.com/1"
    mock_bb.sessions.debug.return_value = mock_debug

    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start = MagicMock()
    mock_start.data.session_id = "sh-1"
    mock_sh.sessions.start.return_value = mock_start
    mock_exec = MagicMock()
    mock_exec.data.result.success = True
    mock_exec.data.result.message = "Done"
    mock_sh.sessions.execute.return_value = mock_exec

    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
    )

    with patch("aperio.navigator.runner.time") as mock_time:
        mock_time.sleep = MagicMock()
        runner.run(profile={"name": "Jane"})

    # Only 1 act() call (Application tab) — no resume upload
    assert mock_sh.sessions.act.call_count == 1
    assert mock_sh.sessions.observe.call_count == 1


@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_builds_instruction_with_profile_data(MockBrowserbase, MockStagehand):
    """The execute instruction should contain profile data."""
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-1"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.bb.com/1"
    mock_bb.sessions.debug.return_value = mock_debug

    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start = MagicMock()
    mock_start.data.session_id = "sh-1"
    mock_sh.sessions.start.return_value = mock_start
    mock_exec = MagicMock()
    mock_exec.data.result.success = True
    mock_exec.data.result.message = "Done"
    mock_sh.sessions.execute.return_value = mock_exec

    runner = NavigatorRunner(
        submission_package={"resume": "Expert Python developer", "cover_letter": "Dear Manager"},
        confidence_scores={},
        job_url="https://example.com",
    )

    with patch("aperio.navigator.runner.time") as mock_time:
        mock_time.sleep = MagicMock()
        runner.run(profile={
            "name": "Jane Doe",
            "email": "jane@test.com",
            "phone": "555-1234",
            "location": "SF",
            "skills": ["Python", "SQL"],
            "preferences_json": {"salary": "$120k-$150k", "remote_type": "remote"},
            "additional_info": "I thrive in fast-paced startup environments and love building developer tools.",
        })

    execute_call = mock_sh.sessions.execute.call_args
    instruction = execute_call.kwargs["execute_options"]["instruction"]
    assert "Jane Doe" in instruction
    assert "jane@test.com" in instruction
    assert "555-1234" in instruction
    assert "Python, SQL" in instruction
    assert "Expert Python developer" in instruction
    assert "Dear Manager" in instruction
    assert "$120k-$150k" in instruction
    assert "remote" in instruction
    assert "ADDITIONAL CONTEXT FROM CANDIDATE" in instruction
    assert "fast-paced startup environments" in instruction


@patch("aperio.navigator.runner.Stagehand")
@patch("aperio.navigator.runner.Browserbase")
def test_run_session_end_called_even_on_error(MockBrowserbase, MockStagehand):
    """Session cleanup should happen even when execute fails."""
    mock_bb = MagicMock()
    MockBrowserbase.return_value = mock_bb
    mock_bb_session = MagicMock()
    mock_bb_session.id = "bb-1"
    mock_bb.sessions.create.return_value = mock_bb_session
    mock_debug = MagicMock()
    mock_debug.debugger_fullscreen_url = "https://live.bb.com/1"
    mock_bb.sessions.debug.return_value = mock_debug

    mock_sh = MagicMock()
    MockStagehand.return_value = mock_sh
    mock_start = MagicMock()
    mock_start.data.session_id = "sh-1"
    mock_sh.sessions.start.return_value = mock_start
    mock_sh.sessions.execute.side_effect = RuntimeError("Timeout")

    runner = NavigatorRunner(
        submission_package={},
        confidence_scores={},
        job_url="https://example.com",
    )
    result = runner.run(profile={"name": "Test"})

    assert result["success"] is False
    mock_sh.sessions.end.assert_called_once_with("sh-1")
