from __future__ import annotations

import logging
from typing import Any

from .config import RAW_COLUMNS, Settings
from .discovery import discover_categories
from .exporter import write_exports
from .http import build_fetcher
from .models import CategoryRecord
from .parsing import parse_product_row
from .scraper import scrape_category
from .utils import append_jsonl, load_jsonl, read_json, write_json, write_jsonl

logger = logging.getLogger(__name__)


def _build_settings_from_args(args) -> Settings:
    settings = Settings(
        output_dir=args.output_dir,
        cache_dir=args.cache_dir,
        timeout_seconds=args.timeout,
        rate_limit_seconds=args.rate_limit,
        fetch_mode=args.fetch_mode,
        enrich_details=args.enrich_details,
        force_refresh=args.force_refresh,
        resume=args.resume,
        max_pages=args.max_pages,
        log_level=args.log_level,
    )
    settings.ensure_directories()
    return settings


def _categories_to_records(payload: list[dict[str, Any]]) -> list[CategoryRecord]:
    return [CategoryRecord(**item) for item in payload]


def run_discover(args) -> list[dict[str, object]]:
    settings = _build_settings_from_args(args)
    fetcher = build_fetcher(settings)
    try:
        categories = discover_categories(fetcher, settings)
    finally:
        fetcher.close()
    payload = [category.to_dict() for category in categories]
    write_json(settings.categories_path, payload)
    return payload


def run_scrape(args) -> list[dict[str, object]]:
    settings = _build_settings_from_args(args)
    if settings.categories_path.exists():
        categories_payload = read_json(settings.categories_path)
    else:
        categories_payload = run_discover(args)
    categories = _categories_to_records(categories_payload)
    existing_rows = load_jsonl(settings.scraped_path) if settings.resume else []
    seen_keys = {
        (
            str(row.get("product_url", "")),
            str(row.get("source_category", "")),
            str(row.get("source_subcategory", "")),
        )
        for row in existing_rows
    }

    if not settings.resume:
        write_jsonl(settings.scraped_path, [])

    fetcher = build_fetcher(settings)
    new_rows: list[dict[str, object]] = []
    try:
        for category in categories:
            category_rows = scrape_category(fetcher, settings, category)
            for row in category_rows:
                key = (
                    str(row.get("product_url", "")),
                    str(row.get("source_category", "")),
                    str(row.get("source_subcategory", "")),
                )
                if key in seen_keys:
                    continue
                cleaned = {column: row.get(column, "") for column in RAW_COLUMNS}
                append_jsonl(settings.scraped_path, cleaned)
                new_rows.append(cleaned)
                seen_keys.add(key)
    finally:
        fetcher.close()
    return existing_rows + new_rows


def run_parse(args) -> list[dict[str, object]]:
    settings = _build_settings_from_args(args)
    raw_rows = load_jsonl(settings.scraped_path)
    parsed_rows: list[dict[str, object]] = []
    for raw_row in raw_rows:
        combined = dict(raw_row)
        combined.update(parse_product_row(combined))
        parsed_rows.append(combined)
    write_jsonl(settings.parsed_path, parsed_rows)
    return parsed_rows


def run_export(args) -> list[dict[str, object]]:
    settings = _build_settings_from_args(args)
    parsed_rows = load_jsonl(settings.parsed_path)
    write_exports(parsed_rows, settings.csv_path, settings.xlsx_path)
    return parsed_rows


def run_all(args) -> list[dict[str, object]]:
    run_discover(args)
    run_scrape(args)
    parsed_rows = run_parse(args)
    write_exports(parsed_rows, _build_settings_from_args(args).csv_path, _build_settings_from_args(args).xlsx_path)
    return parsed_rows

