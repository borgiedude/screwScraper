from __future__ import annotations

import pytest

from scrooz_screws.parsing import extract_pack_info, normalize_price, parse_product_row


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Box 250", ("box", 250)),
        ("Carton 1000", ("carton", 1000)),
        ("Bundle 2000pc", ("bundle", 2000)),
        ("CTN 4000", ("carton", 4000)),
        ("pk 100", ("pack", 100)),
    ],
)
def test_extract_pack_info(text: str, expected: tuple[str, int]) -> None:
    info = extract_pack_info(text)
    assert (info.pack_type, info.pack_qty) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("now only $25.33", 25.33),
        ("WAS $95.21 SAVE $15.90", 95.21),
        ("$1,234.56", 1234.56),
    ],
)
def test_normalize_price(text: str, expected: float) -> None:
    assert normalize_price(text) == expected


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        (
            "10g x 65mm Roofing Screws Hex Head Class 4 Box 250",
            {
                "screw_type": "roofing screw",
                "gauge": "10g",
                "length_mm": 65.0,
                "finish": "class 4",
                "head_type": "hex head",
                "pack_type": "box",
                "pack_qty": 250,
            },
        ),
        (
            "316 Stainless 10g x 50mm Decking Screws Torx Box 200",
            {
                "screw_type": "decking screw",
                "material": "316 stainless steel",
                "drive_type": "Torx",
                "length_mm": 50.0,
                "pack_qty": 200,
            },
        ),
        (
            "M6 x 50mm Coach Screws Galvanised Box 25",
            {
                "screw_type": "coach screw",
                "gauge": "M6",
                "diameter_mm": 6.0,
                "length_mm": 50.0,
                "finish": "galvanised",
                "pack_qty": 25,
            },
        ),
    ],
)
def test_parse_product_row(title: str, expected: dict[str, object]) -> None:
    row = {
        "product_title_raw": title,
        "source_category": "",
        "source_subcategory": "",
        "pack_text_raw": "",
        "price_text_raw": "",
        "price_aud": None,
        "detail_material_raw": "",
        "detail_finish_raw": "",
        "detail_head_type_raw": "",
        "detail_drive_type_raw": "",
        "detail_thread_type_raw": "",
        "detail_point_type_raw": "",
        "detail_brand_raw": "",
        "detail_description_raw": "",
    }
    parsed = parse_product_row(row)
    for key, value in expected.items():
        assert parsed[key] == value

