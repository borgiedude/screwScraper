class ScroozScraperError(RuntimeError):
    """Base exception for scraper failures."""


class FetchError(ScroozScraperError):
    """Raised when a network or fetch problem occurs."""


class BotChallengeError(FetchError):
    """Raised when the site returns a Cloudflare or JavaScript challenge page."""

