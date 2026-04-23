from __future__ import annotations

import logging
import time
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import Settings
from .exceptions import BotChallengeError, FetchError
from .selectors import CHALLENGE_MARKERS
from .utils import cache_path_for_url

logger = logging.getLogger(__name__)


class CacheStore:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def read(self, url: str) -> str | None:
        path = cache_path_for_url(self.cache_dir, url)
        if path.exists():
            return path.read_text(encoding="utf-8")
        return None

    def write(self, url: str, text: str) -> None:
        path = cache_path_for_url(self.cache_dir, url)
        path.write_text(text, encoding="utf-8")


class HTTPFetcher:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cache = CacheStore(settings.cache_dir)
        self._last_fetch_time = 0.0
        self.session = requests.Session()
        retry = Retry(
            total=settings.retry_total,
            read=settings.retry_total,
            connect=settings.retry_total,
            backoff_factor=settings.retry_backoff_factor,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update(
            {
                "User-Agent": settings.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-AU,en;q=0.9",
                "Cache-Control": "no-cache",
            }
        )

    def close(self) -> None:
        self.session.close()

    def get(self, url: str) -> str:
        if not self.settings.force_refresh:
            cached = self.cache.read(url)
            if cached is not None:
                return cached

        elapsed = time.monotonic() - self._last_fetch_time
        if elapsed < self.settings.rate_limit_seconds:
            time.sleep(self.settings.rate_limit_seconds - elapsed)

        logger.info("Fetching %s", url)
        try:
            response = self.session.get(url, timeout=self.settings.timeout_seconds)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise FetchError(f"Request failed for {url}: {exc}") from exc
        finally:
            self._last_fetch_time = time.monotonic()

        text = response.text
        if any(marker in text for marker in CHALLENGE_MARKERS):
            raise BotChallengeError(
                "Scrooz returned a Cloudflare/JavaScript challenge page. "
                "Try `--fetch-mode playwright` after installing the browser extra."
            )

        self.cache.write(url, text)
        return text


class PlaywrightFetcher:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cache = CacheStore(settings.cache_dir)
        self._last_fetch_time = 0.0
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:  # pragma: no cover - exercised only with optional extra installed
            raise FetchError(
                "Playwright is not installed. Install with `python3 -m pip install -e .[browser]`."
            ) from exc
        self._sync_playwright = sync_playwright
        self._playwright = None
        self._browser = None

    def _ensure_browser(self) -> None:
        if self._browser is not None:
            return
        self._playwright = self._sync_playwright().start()
        self._browser = self._playwright.chromium.launch(headless=True)

    def close(self) -> None:
        if self._browser is not None:
            self._browser.close()
            self._browser = None
        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None

    def get(self, url: str) -> str:
        if not self.settings.force_refresh:
            cached = self.cache.read(url)
            if cached is not None:
                return cached

        elapsed = time.monotonic() - self._last_fetch_time
        if elapsed < self.settings.rate_limit_seconds:
            time.sleep(self.settings.rate_limit_seconds - elapsed)

        self._ensure_browser()
        logger.info("Fetching with Playwright %s", url)
        page = self._browser.new_page(user_agent=self.settings.user_agent)
        try:
            page.goto(url, timeout=int(self.settings.timeout_seconds * 1000), wait_until="networkidle")
            text = page.content()
        except Exception as exc:  # pragma: no cover - browser fallback is optional
            raise FetchError(f"Playwright fetch failed for {url}: {exc}") from exc
        finally:
            page.close()
            self._last_fetch_time = time.monotonic()

        self.cache.write(url, text)
        return text


def build_fetcher(settings: Settings) -> HTTPFetcher | PlaywrightFetcher:
    if settings.fetch_mode == "playwright":
        return PlaywrightFetcher(settings)
    return HTTPFetcher(settings)

