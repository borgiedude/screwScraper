from __future__ import annotations

from pathlib import Path

from scrooz_screws.config import Settings
from scrooz_screws.discovery import discover_categories


class FakeFetcher:
    def __init__(self, mapping: dict[str, str]) -> None:
        self.mapping = mapping

    def get(self, url: str) -> str:
        return self.mapping[url]


def read_fixture(name: str) -> str:
    fixture_dir = Path(__file__).parent / "fixtures"
    return (fixture_dir / name).read_text(encoding="utf-8")


def test_discover_leaf_categories_from_html_fixtures() -> None:
    settings = Settings()
    fetcher = FakeFetcher(
        {
            settings.screws_url: read_fixture("screws_root.html"),
            "https://www.scrooz.com.au/screws/self-tapping-screws/": read_fixture(
                "self_tapping_category.html"
            ),
            "https://www.scrooz.com.au/screws/roofing-screws/": read_fixture("roofing_category.html"),
            "https://www.scrooz.com.au/screws/landscaping-screws/": "<html><main><h1>Landscaping Screws</h1></main></html>",
        }
    )

    categories = discover_categories(fetcher, settings)
    discovered_urls = {category.url for category in categories}

    assert "https://www.scrooz.com.au/screws/self-tapping-screws/" in discovered_urls
    assert "https://www.scrooz.com.au/screws/roofing-screws/razr-roofing-for-wood/" in discovered_urls
    assert "https://www.scrooz.com.au/screws/roofing-screws/series-500-roofing-screws/" in discovered_urls
