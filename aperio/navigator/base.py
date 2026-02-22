from abc import ABC, abstractmethod


class ATSAdapter(ABC):
    """Abstract base class for ATS (Applicant Tracking System) adapters.

    Each adapter knows how to interact with a specific ATS platform,
    detecting its URL pattern, extracting form fields, classifying page
    types, and locating navigation controls.
    """

    @abstractmethod
    def detect(self, url: str) -> bool:
        """Return True if this adapter handles the given URL."""

    @abstractmethod
    def extract_fields(self, dom: str) -> list[dict]:
        """Extract all form fields from the current page DOM."""

    @abstractmethod
    def get_page_type(self, dom: str) -> str:
        """Classify current page.

        Returns one of: basic_info, work_history, education,
        upload, questions, review, unknown.
        """

    @abstractmethod
    def get_next_action(self, dom: str) -> str | None:
        """Return CSS selector for next/continue/submit button, or None."""
