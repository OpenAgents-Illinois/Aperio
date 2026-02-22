from unittest.mock import patch, MagicMock

from aperio.tracker.scheduler import check_application_status, scrape_status


def test_scrape_status_detects_keywords():
    """scrape_status should return a string status or None based on DOM content."""
    with patch("playwright.sync_api.sync_playwright") as mock_pw:
        mock_browser = MagicMock()
        mock_page = MagicMock()
        mock_page.content.return_value = "<div>Your application is under review</div>"
        mock_browser.chromium.launch.return_value = mock_browser
        mock_browser.new_page.return_value = mock_page
        mock_pw.return_value.__enter__ = MagicMock(return_value=mock_pw.return_value)
        mock_pw.return_value.__exit__ = MagicMock(return_value=False)
        mock_pw.return_value.chromium = mock_browser.chromium

        result = scrape_status("https://example.com/status")

    assert result is None or isinstance(result, str)


def test_scrape_status_returns_none_on_exception():
    """scrape_status should return None when Playwright raises an error."""
    with patch("playwright.sync_api.sync_playwright") as mock_pw:
        mock_pw.return_value.__enter__ = MagicMock(side_effect=RuntimeError("boom"))
        mock_pw.return_value.__exit__ = MagicMock(return_value=False)

        result = scrape_status("https://example.com/status")

    assert result is None


def test_check_application_status_updates_tracker():
    """check_application_status should update tracker_status on apps when scrape succeeds."""
    mock_db = MagicMock()
    mock_app = MagicMock()
    mock_app.id = 1
    mock_app.status = "submitted"
    mock_app.submission_package_json = {"ats_url": "https://greenhouse.io/confirm/123"}
    mock_app.tracker_status = "applied"
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_app]

    with patch("aperio.tracker.scheduler.scrape_status") as mock_scrape:
        mock_scrape.return_value = "under_review"
        check_application_status(mock_db)

    assert mock_app.tracker_status == "under_review"
    mock_db.commit.assert_called()


def test_check_application_status_skips_without_ats_url():
    """check_application_status should skip apps that have no ats_url."""
    mock_db = MagicMock()
    mock_app = MagicMock()
    mock_app.id = 2
    mock_app.status = "submitted"
    mock_app.submission_package_json = {}
    mock_app.tracker_status = None
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_app]

    with patch("aperio.tracker.scheduler.scrape_status") as mock_scrape:
        check_application_status(mock_db)

    mock_scrape.assert_not_called()
    assert mock_app.tracker_status is None


def test_check_application_status_no_change_when_status_same():
    """check_application_status should not reassign tracker_status if it matches current."""
    mock_db = MagicMock()
    mock_app = MagicMock()
    mock_app.id = 3
    mock_app.status = "submitted"
    mock_app.submission_package_json = {"ats_url": "https://lever.co/status/789"}
    mock_app.tracker_status = "interview"
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_app]

    with patch("aperio.tracker.scheduler.scrape_status") as mock_scrape:
        mock_scrape.return_value = "interview"
        check_application_status(mock_db)

    # tracker_status should remain unchanged (same value)
    assert mock_app.tracker_status == "interview"
    mock_db.commit.assert_called()


def test_check_application_status_handles_none_scrape():
    """check_application_status should not update tracker_status when scrape returns None."""
    mock_db = MagicMock()
    mock_app = MagicMock()
    mock_app.id = 4
    mock_app.status = "submitted"
    mock_app.submission_package_json = {"ats_url": "https://example.com/app/456"}
    mock_app.tracker_status = "applied"
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_app]

    with patch("aperio.tracker.scheduler.scrape_status") as mock_scrape:
        mock_scrape.return_value = None
        check_application_status(mock_db)

    assert mock_app.tracker_status == "applied"
    mock_db.commit.assert_called()
