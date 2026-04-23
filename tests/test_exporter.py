from __future__ import annotations

from pathlib import Path

from scrooz_screws.exporter import write_exports


def test_write_exports_creates_csv_and_xlsx(tmp_path: Path) -> None:
    rows = [
        {
            "source_category": "Roofing Screws",
            "source_subcategory": "Series 500 Roofing Screws",
            "screw_type": "roofing screw",
            "application": "roofing",
            "gauge": "12g",
            "diameter_mm": None,
            "length_mm": 65.0,
            "material": "Steel",
            "finish": "galvanised",
            "head_type": "roofing hex head with washer",
            "drive_type": '5/16"',
            "thread_type": "",
            "point_type": "tek metal self drill",
            "brand": "Scrooz",
            "pack_type": "box",
            "pack_qty": 250,
            "units_per_pack": 250,
            "price_aud": 89.50,
            "availability_raw": "In Stock",
            "product_title_raw": "12g x 65mm Series 500 Roofing Screws Galvanised Box 250",
            "product_url": "https://www.scrooz.com.au/example-product",
            "sku_or_product_code": "SR500-1265-250",
            "pack_text_raw": "Box 250",
            "price_text_raw": "now only $89.50",
            "detail_brand_raw": "Scrooz",
            "detail_material_raw": "Steel",
            "detail_finish_raw": "Galvanised",
            "detail_head_type_raw": "Roofing Hex Head w/ Washer",
            "detail_drive_type_raw": '5/16"',
            "detail_thread_type_raw": "",
            "detail_point_type_raw": "Tek Metal Self Drill",
            "detail_description_raw": "Synthetic fixture row",
            "listing_url": "https://www.scrooz.com.au/screws/roofing-screws/series-500-roofing-screws/",
            "listing_page_num": 1,
            "notes_parse_warnings": "",
        }
    ]

    csv_path = tmp_path / "scrooz_screws.csv"
    xlsx_path = tmp_path / "scrooz_screws.xlsx"
    frame = write_exports(rows, csv_path, xlsx_path)

    assert len(frame) == 1
    assert csv_path.exists()
    assert xlsx_path.exists()
