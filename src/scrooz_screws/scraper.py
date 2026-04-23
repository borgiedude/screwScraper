from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from bs4 import BeautifulSoup, Tag

from .config import Settings
from .models import CategoryRecord
from .parsing import extract_pack_info, normalize_price
from .selectors import (
    AVAILABILITY_PATTERN,
    DETAIL_LABEL_ALIASES,
    PRICE_PATTERN,
    PRODUCT_CONTAINER_SELECTORS,
    PRODUCT_LINK_SELECTORS,
    SCREW_KEYWORDS,
)
from .utils import (
    clean_text_list,
    is_single_slug_product_url,
    make_absolute_url,
    normalize_whitespace,
    same_domain_url,
)

logger = logging.getLogger(__name__)

DETAIL_LINE_PATTERN = re.compile(r"^\s*([^:]{2,40})\s*:\s*(.+?)\s*$")


@dataclass(slots=True)
class ProductCandidate:
    title: str
    product_url: str
    card_text: str
    price_text: str
    availability_raw: str


def _build_page_url(base_url: str, page_num: int) -> str:
    if page_num <= 1:
        return base_url
    parsed = urlparse(base_url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["pgnum"] = str(page_num)
    return urlunparse(parsed._replace(query=urlencode(query)))


def _looks_like_product_title(text: str) -> bool:
    lowered = text.lower()
    if len(text) < 8:
        return False
    if any(keyword in lowered for keyword in SCREW_KEYWORDS):
        return True
    return bool(re.search(r"\b(?:\d{1,2}g|m\d+|\d+(?:\.\d+)?mm)\b", lowered))


def _card_text(container: Tag) -> str:
    return normalize_whitespace(container.get_text(" ", strip=True))


def _best_product_anchor(container: Tag, base_url: str) -> tuple[str, str]:
    best_url = ""
    best_title = ""
    for selector in PRODUCT_LINK_SELECTORS:
        for anchor in container.select(selector):
            href = anchor.get("href")
            title = normalize_whitespace(anchor.get_text(" ", strip=True))
            url = make_absolute_url(base_url, href)
            if not url or not same_domain_url(url, base_url) or not is_single_slug_product_url(url):
                continue
            if title and len(title) > len(best_title):
                best_url = url
                best_title = title
    return best_title, best_url


def _extract_price_text(text: str) -> str:
    matches = PRICE_PATTERN.findall(text)
    if not matches:
        return ""
    return f"${matches[-1]}"


def _extract_availability_text(text: str) -> str:
    match = AVAILABILITY_PATTERN.search(text)
    return normalize_whitespace(match.group(0)) if match else ""


def _candidate_from_container(container: Tag, base_url: str) -> ProductCandidate | None:
    if len(container.find_all("a", href=True)) > 6:
        return None
    title, product_url = _best_product_anchor(container, base_url)
    if not product_url or not title or not _looks_like_product_title(title):
        return None
    card_text = _card_text(container)
    if len(card_text) > 700 or card_text.count("$") > 3:
        return None
    price_text = _extract_price_text(card_text)
    availability = _extract_availability_text(card_text)
    if not price_text and "add to cart" not in card_text.lower():
        return None
    return ProductCandidate(
        title=title,
        product_url=product_url,
        card_text=card_text,
        price_text=price_text,
        availability_raw=availability,
    )


def _extract_from_containers(soup: BeautifulSoup, base_url: str) -> list[ProductCandidate]:
    results: list[ProductCandidate] = []
    for selector in PRODUCT_CONTAINER_SELECTORS:
        for container in soup.select(selector):
            candidate = _candidate_from_container(container, base_url)
            if candidate:
                results.append(candidate)
        if results:
            break
    return _dedupe_candidates(results)


def _extract_from_anchor_neighborhoods(soup: BeautifulSoup, base_url: str) -> list[ProductCandidate]:
    results: list[ProductCandidate] = []
    for anchor in soup.select("a[href]"):
        href = anchor.get("href")
        title = normalize_whitespace(anchor.get_text(" ", strip=True))
        product_url = make_absolute_url(base_url, href)
        if not product_url or not title or not _looks_like_product_title(title):
            continue
        if not same_domain_url(product_url, base_url) or not is_single_slug_product_url(product_url):
            continue
        container: Tag | None = anchor
        for _ in range(3):
            if container is None:
                break
            text = _card_text(container)
            price_text = _extract_price_text(text)
            if price_text:
                results.append(
                    ProductCandidate(
                        title=title,
                        product_url=product_url,
                        card_text=text,
                        price_text=price_text,
                        availability_raw=_extract_availability_text(text),
                    )
                )
                break
            container = container.parent if isinstance(container.parent, Tag) else None
    return _dedupe_candidates(results)


def _dedupe_candidates(candidates: Iterable[ProductCandidate]) -> list[ProductCandidate]:
    deduped: dict[str, ProductCandidate] = {}
    for candidate in candidates:
        deduped[candidate.product_url] = candidate
    return list(deduped.values())


def extract_listing_products(
    html: str,
    base_url: str,
    category: CategoryRecord,
    listing_url: str,
    listing_page_num: int,
) -> list[dict[str, object]]:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.select_one("main") or soup.select_one("article") or soup
    candidates = _extract_from_containers(root, base_url) or _extract_from_anchor_neighborhoods(
        root, base_url
    )
    rows: list[dict[str, object]] = []
    for candidate in candidates:
        pack_info = extract_pack_info(candidate.title)
        rows.append(
            {
                "source_category": category.source_category,
                "source_subcategory": category.source_subcategory,
                "listing_url": listing_url,
                "listing_page_num": listing_page_num,
                "product_title_raw": candidate.title,
                "product_url": candidate.product_url,
                "sku_or_product_code": "",
                "price_text_raw": candidate.price_text,
                "price_aud": normalize_price(candidate.price_text),
                "availability_raw": candidate.availability_raw,
                "pack_text_raw": pack_info.pack_text_raw,
                "detail_brand_raw": "",
                "detail_material_raw": "",
                "detail_finish_raw": "",
                "detail_head_type_raw": "",
                "detail_drive_type_raw": "",
                "detail_thread_type_raw": "",
                "detail_point_type_raw": "",
                "detail_description_raw": "",
            }
        )
    return rows


def extract_product_detail(html: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.select_one("main") or soup.select_one("article") or soup
    lines = clean_text_list(root.stripped_strings)
    detail: dict[str, str] = {
        "sku_or_product_code": "",
        "detail_brand_raw": "",
        "detail_material_raw": "",
        "detail_finish_raw": "",
        "detail_head_type_raw": "",
        "detail_drive_type_raw": "",
        "detail_thread_type_raw": "",
        "detail_point_type_raw": "",
        "detail_description_raw": "",
        "availability_raw": "",
    }

    description_lines: list[str] = []
    for line in lines:
        if not detail["availability_raw"]:
            availability = _extract_availability_text(line)
            if availability:
                detail["availability_raw"] = availability
        match = DETAIL_LINE_PATTERN.match(line)
        if not match:
            description_lines.append(line)
            continue
        label = normalize_whitespace(match.group(1)).lower()
        value = normalize_whitespace(match.group(2))
        for field_name, aliases in DETAIL_LABEL_ALIASES.items():
            if label in aliases and value:
                detail[field_name] = value
                break
        else:
            description_lines.append(line)

    detail["detail_description_raw"] = " | ".join(description_lines[:30])
    return detail


def scrape_category(fetcher, settings: Settings, category: CategoryRecord) -> list[dict[str, object]]:
    all_rows: list[dict[str, object]] = []
    seen_urls: set[str] = set()
    for page_num in range(1, settings.max_pages + 1):
        page_url = _build_page_url(category.url, page_num)
        html = fetcher.get(page_url)
        page_rows = extract_listing_products(
            html=html,
            base_url=settings.base_url,
            category=category,
            listing_url=page_url,
            listing_page_num=page_num,
        )
        new_rows = [row for row in page_rows if str(row["product_url"]) not in seen_urls]
        if not new_rows:
            break
        for row in new_rows:
            seen_urls.add(str(row["product_url"]))
            if settings.enrich_details:
                try:
                    detail_html = fetcher.get(str(row["product_url"]))
                    row.update({k: v for k, v in extract_product_detail(detail_html).items() if v})
                except Exception as exc:  # pragma: no cover - live detail fetch failures depend on environment
                    logger.warning("Detail enrichment failed for %s: %s", row["product_url"], exc)
            all_rows.append(row)
    logger.info(
        "Scraped %s products from %s / %s",
        len(all_rows),
        category.source_category,
        category.source_subcategory or "(top level)",
    )
    return all_rows
