from __future__ import annotations

from pathlib import Path

from scrooz_screws.models import CategoryRecord
from scrooz_screws.scraper import extract_listing_products, extract_product_detail


def read_fixture(name: str) -> str:
    fixture_dir = Path(__file__).parent / "fixtures"
    return (fixture_dir / name).read_text(encoding="utf-8")


def test_extract_listing_products_from_fixture() -> None:
    category = CategoryRecord(
        source_category="Self Tapping Screws",
        source_subcategory="",
        url="https://www.scrooz.com.au/screws/self-tapping-screws/",
        parent_url="https://www.scrooz.com.au/screws/",
        depth=2,
        discovered_from="https://www.scrooz.com.au/screws/",
    )
    rows = extract_listing_products(
        html=read_fixture("listing_page.html"),
        base_url="https://www.scrooz.com.au",
        category=category,
        listing_url=category.url,
        listing_page_num=1,
    )

    assert len(rows) == 2
    assert rows[0]["source_category"] == "Self Tapping Screws"
    assert rows[0]["price_aud"] is not None
    assert rows[0]["product_url"].startswith("https://www.scrooz.com.au/")


def test_extract_product_detail_from_fixture() -> None:
    detail = extract_product_detail(read_fixture("product_detail.html"))

    assert detail["sku_or_product_code"] == "STP-4G16-PAN-BZP-1000"
    assert detail["detail_brand_raw"] == "Scrooz"
    assert detail["detail_material_raw"] == "Steel"
    assert detail["detail_head_type_raw"] == "Pan Head"
    assert detail["detail_point_type_raw"] == "Needle Point"
    assert detail["availability_raw"] == "In Stock"
