from aperio.navigator.base import ATSAdapter
from aperio.navigator.generic import GenericAdapter

PAUSE_SIGNALS = [
    "captcha",
    "recaptcha",
    "verify you are human",
    "mfa",
    "two-factor",
]


class NavigatorRunner:
    """Perception-action loop for navigating ATS application forms.

    The runner holds the submission package (resume, cover letter,
    profile snapshot, ATS answers) and drives form-filling through
    an ATSAdapter.  It can detect pause signals (CAPTCHAs, MFA)
    that require human intervention.
    """

    def __init__(
        self,
        submission_package: dict,
        confidence_scores: dict,
        job_url: str,
    ) -> None:
        self.package = submission_package
        self.scores = confidence_scores
        self.job_url = job_url
        self.adapter: ATSAdapter = GenericAdapter()
        self.pause_reason: str | None = None

    def _map_field(self, label: str, profile: dict) -> str | None:
        """Map a form field label to a value from the user profile."""
        label = label.lower()
        mapping = {
            "name": profile.get("name"),
            "full name": profile.get("name"),
            "first name": (
                (profile.get("name") or "").split()[0]
                if profile.get("name")
                else None
            ),
            "last name": (
                (profile.get("name") or "").split()[-1]
                if profile.get("name")
                else None
            ),
            "email": profile.get("email"),
            "phone": profile.get("phone"),
            "location": profile.get("location"),
            "linkedin": profile.get("linkedin_url"),
            "cover letter": self.package.get("cover_letter"),
        }
        return mapping.get(label)

    def check_pause_signals(self, dom: str) -> str | None:
        """Check DOM content for signals that require human intervention.

        Returns a description of the detected signal, or None if the
        page is safe to proceed with automated filling.
        """
        dom_lower = dom.lower()
        for signal in PAUSE_SIGNALS:
            if signal in dom_lower:
                return f"Detected: {signal}"
        return None
