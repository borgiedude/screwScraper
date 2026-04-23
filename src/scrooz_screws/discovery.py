from __future__ import annotations

import logging
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from .config import Settings
from .models import CategoryRecord
from .selectors import CHILD_CATEGORY_LINK_SELECTORS, IGNORED_LINK_TEXT, ROOT_CATEGORY_LINK_SELECTORS
from .utils import (
    dedupe_dict_rows,
    make_absolute_url,
    normalize_whitespace,
    path_startswith,
    same_domain_url,
    url_path_depth,
)

logger = logging.getLogger(__name__)


def _iter_links(html: str, base_url: str, selectors: tuple[str, ...]) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    links: list[dict[str, str]] = []
    for selector in selectors:
        for anchor in soup.select(selector):
            href = anchor.get("href")
            text = normalize_whitespace(anchor.get_text(" ", strip=True))
            if not href or not text:
                continue
            text_lower = text.lower()
            if text_lower in IGNORED_LINK_TEXT or text_lower.startswith("all "):
                continue
            url = make_absolute_url(base_url, href)
            if not same_domain_url(url, base_url):
                continue
            links.append({"text": text, "url": url})
    return dedupe_dict_rows(links, ("url",))


def _is_section_link(url: str, expected_depth: int) -> bool:
    parsed = urlparse(url)
    path = parsed.path
    return path.startswith("/screws/") and url_path_depth(url) == expected_depth and not parsed.query


def discover_categories(fetcher, settings: Settings) -> list[CategoryRecord]:
    root_html = fetcher.get(settings.screws_url)
    top_links = [
        link
        for link in _iter_links(root_html, settings.base_url, ROOT_CATEGORY_LINK_SELECTORS)
        if _is_section_link(link["url"], expected_depth=2)
    ]
    logger.info("Discovered %s top-level screw categories", len(top_links))

    discovered: list[CategoryRecord] = []
    for top_link in top_links:
        category_name = top_link["text"]
        category_url = top_link["url"]
        category_html = fetcher.get(category_url)
        child_links = [
            link
            for link in _iter_links(category_html, settings.base_url, CHILD_CATEGORY_LINK_SELECTORS)
            if url_path_depth(link["url"]) == 3 and path_startswith(link["url"], category_url)
        ]
        child_links = [link for link in child_links if link["url"] != category_url]
        if child_links:
            for child_link in child_links:
                discovered.append(
                    CategoryRecord(
                        source_category=category_name,
                        source_subcategory=child_link["text"],
                        url=child_link["url"],
                        parent_url=category_url,
                        depth=3,
                        discovered_from=settings.screws_url,
                    )
                )
        else:
            discovered.append(
                CategoryRecord(
                    source_category=category_name,
                    source_subcategory="",
                    url=category_url,
                    parent_url=settings.screws_url,
                    depth=2,
                    discovered_from=settings.screws_url,
                )
            )

    deduped = {
        record.url: record
        for record in discovered
    }
    result = list(deduped.values())
    result.sort(key=lambda record: (record.source_category.lower(), record.source_subcategory.lower()))
    logger.info("Resolved %s leaf categories for scraping", len(result))
    return result
