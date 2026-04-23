from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urljoin

RAW_COLUMNS = [
    "source_category",
    "source_subcategory",
    "listing_url",
    "listing_page_num",
    "product_title_raw",
    "product_url",
    "sku_or_product_code",
    "price_text_raw",
    "price_aud",
    "availability_raw",
    "pack_text_raw",
    "detail_brand_raw",
    "detail_material_raw",
    "detail_finish_raw",
    "detail_head_type_raw",
    "detail_drive_type_raw",
    "detail_thread_type_raw",
    "detail_point_type_raw",
    "detail_description_raw",
]

PARSED_COLUMNS = [
    "screw_type",
    "application",
    "gauge",
    "diameter_mm",
    "length_mm",
    "material",
    "finish",
    "head_type",
    "drive_type",
    "thread_type",
    "point_type",
    "brand",
    "pack_type",
    "pack_qty",
    "units_per_pack",
    "notes_parse_warnings",
]

COLUMN_ORDER = [
    "source_category",
    "source_subcategory",
    "screw_type",
    "application",
    "gauge",
    "diameter_mm",
    "length_mm",
    "material",
    "finish",
    "head_type",
    "drive_type",
    "thread_type",
    "point_type",
    "brand",
    "pack_type",
    "pack_qty",
    "units_per_pack",
    "price_aud",
    "availability_raw",
    "product_title_raw",
    "product_url",
    "sku_or_product_code",
    "pack_text_raw",
    "price_text_raw",
    "detail_brand_raw",
    "detail_material_raw",
    "detail_finish_raw",
    "detail_head_type_raw",
    "detail_drive_type_raw",
    "detail_thread_type_raw",
    "detail_point_type_raw",
    "detail_description_raw",
    "listing_url",
    "listing_page_num",
    "notes_parse_warnings",
]


@dataclass(slots=True)
class Settings:
    base_url: str = "https://www.scrooz.com.au"
    screws_path: str = "/screws/"
    timeout_seconds: float = 20.0
    rate_limit_seconds: float = 1.0
    retry_total: int = 4
    retry_backoff_factor: float = 1.0
    user_agent: str = (
        "scrooz-screws/0.1 (+https://www.scrooz.com.au/screws/; "
        "respectful scraping for local spreadsheet export)"
    )
    cache_dir: Path = field(default_factory=lambda: Path(".cache/scrooz_screws"))
    output_dir: Path = field(default_factory=lambda: Path("outputs"))
    fetch_mode: str = "http"
    enrich_details: bool = True
    force_refresh: bool = False
    resume: bool = True
    max_pages: int = 100
    log_level: str = "INFO"

    @property
    def screws_url(self) -> str:
        return urljoin(self.base_url, self.screws_path)

    @property
    def categories_path(self) -> Path:
        return self.output_dir / "discovered_categories.json"

    @property
    def scraped_path(self) -> Path:
        return self.output_dir / "scraped_products.jsonl"

    @property
    def parsed_path(self) -> Path:
        return self.output_dir / "parsed_products.jsonl"

    @property
    def csv_path(self) -> Path:
        return self.output_dir / "scrooz_screws.csv"

    @property
    def xlsx_path(self) -> Path:
        return self.output_dir / "scrooz_screws.xlsx"

    def ensure_directories(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

