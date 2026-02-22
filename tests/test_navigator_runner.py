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


def test_runner_map_field():
    package = {
        "profile_snapshot": {"name": "Jane Doe", "email": "j@x.com"},
        "cover_letter": "My letter",
    }
    runner = NavigatorRunner(package, {}, job_url="https://x.com")
    assert runner._map_field("email", package["profile_snapshot"]) == "j@x.com"
    assert runner._map_field("first name", package["profile_snapshot"]) == "Jane"
    assert runner._map_field("last name", package["profile_snapshot"]) == "Doe"
    assert runner._map_field("cover letter", package["profile_snapshot"]) == "My letter"


def test_runner_check_pause_signals():
    runner = NavigatorRunner({}, {}, job_url="https://x.com")
    assert runner.check_pause_signals("<div>Please complete the CAPTCHA</div>") is not None
    assert runner.check_pause_signals("<div>Normal form content</div>") is None
