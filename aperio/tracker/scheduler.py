"""APScheduler background tracker for monitoring application status.

Periodically scrapes ATS confirmation pages for submitted applications
and updates their tracker_status based on keyword detection in the DOM.
"""

from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from aperio.config import settings
from aperio.database import Application, SessionLocal


def scrape_status(ats_url: str) -> str | None:
    """Scrape an ATS page and return a status keyword based on DOM content.

    Uses Playwright headless Chromium to load the page, then checks the
    rendered HTML for status-related keywords in priority order.

    Returns:
        A status string ("offer", "rejected", "interview", "phone_screen",
        "under_review", or "applied") if the page loads successfully,
        or None if scraping fails.
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(ats_url, wait_until="networkidle", timeout=15000)
            dom = page.content().lower()
            browser.close()

        if "offer" in dom:
            return "offer"
        if "rejected" in dom or "not selected" in dom:
            return "rejected"
        if "interview" in dom:
            return "interview"
        if "phone screen" in dom or "phone call" in dom:
            return "phone_screen"
        if "under review" in dom or "in review" in dom:
            return "under_review"
        return "applied"
    except Exception:
        return None


def check_application_status(db=None) -> None:
    """Query all submitted applications and update their tracker status.

    For each application with status "submitted" that has an ``ats_url``
    in its submission package, scrape the ATS page and update
    ``tracker_status`` and ``last_tracked_at`` if the status changed.

    Args:
        db: Optional SQLAlchemy session.  When None a new session is
            created from ``SessionLocal`` and closed on exit.  Passing
            a session explicitly is useful for testing.
    """
    close_db = db is None
    if db is None:
        db = SessionLocal()
    try:
        apps = db.query(Application).filter(Application.status == "submitted").all()
        for app in apps:
            ats_url = (app.submission_package_json or {}).get("ats_url")
            if not ats_url:
                continue
            status = scrape_status(ats_url)
            if status and status != app.tracker_status:
                app.tracker_status = status
                app.last_tracked_at = datetime.now(timezone.utc)
        db.commit()
    finally:
        if close_db:
            db.close()


def start_scheduler() -> BackgroundScheduler:
    """Start an APScheduler background job that periodically checks application status.

    The interval is controlled by ``settings.tracker_interval_hours``
    (default: 6 hours).

    Returns:
        The running ``BackgroundScheduler`` instance.
    """
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        check_application_status,
        "interval",
        hours=settings.tracker_interval_hours,
        id="tracker",
    )
    scheduler.start()
    return scheduler
