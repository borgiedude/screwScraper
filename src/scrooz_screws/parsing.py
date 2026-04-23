from __future__ import annotations

import re
from dataclasses import dataclass

from .utils import normalize_whitespace

PRICE_PATTERN = re.compile(r"\$([\d,]+(?:\.\d{2})?)")

PACK_PATTERNS = (
    (re.compile(r"\b(trade box)\b", re.IGNORECASE), "trade box"),
    (re.compile(r"\b(bulk carton)\b", re.IGNORECASE), "bulk carton"),
    (re.compile(r"\b(box)(?:\s+of)?\s*(\d+)\b", re.IGNORECASE), "box"),
    (re.compile(r"\b(carton|ctn)(?:\s+of)?\s*(\d+)\b", re.IGNORECASE), "carton"),
    (re.compile(r"\b(bundle)(?:\s+of)?\s*(\d+)\s*(?:pc|pcs)?\b", re.IGNORECASE), "bundle"),
    (re.compile(r"\b(pack|pk)(?:\s+of)?\s*(\d+)\b", re.IGNORECASE), "pack"),
)

DIMENSION_PATTERN = re.compile(
    r"\b(?P<diameter>(?:\d{1,2}g|M\d+(?:\.\d+)?|\d+(?:\.\d+)?mm))\s*[xX]\s*(?P<length>\d+(?:\.\d+)?)\s*mm\b",
    re.IGNORECASE,
)

KEYWORD_GROUPS = {
    "screw_type": [
        ("roofing screw", (r"\broofing\b",)),
        ("decking screw", (r"\bdeck(?:ing)?\b",)),
        ("self tapping screw", (r"\bself[\s-]?tapping\b", r"\bself[\s-]?tapper\b")),
        ("tek screw", (r"\btek\b",)),
        ("bugle screw", (r"\bbugle\b",)),
        ("coach screw", (r"\bcoach\b",)),
        ("wafer head screw", (r"\bwafer\b",)),
        ("collated screw", (r"\bcollated\b",)),
        ("landscaping screw", (r"\blandscap(?:e|ing)\b",)),
        ("wood screw", (r"\bwood screw\b", r"\bchipboard\b", r"\btimber\b")),
        ("fibre cement screw", (r"\bfibre cement\b",)),
    ],
    "application": [
        ("roofing", (r"\broof(?:ing)?\b", r"\bcladding\b")),
        ("decking", (r"\bdeck(?:ing)?\b",)),
        ("landscaping", (r"\blandscap(?:e|ing)\b", r"\bsleeper\b")),
        ("plasterboard", (r"\bplasterboard\b", r"\bgyprock\b", r"\bdrywall\b")),
        ("timber", (r"\btimber\b", r"\bwood\b")),
        ("metal", (r"\bmetal\b", r"\bsteel\b")),
        ("fibre cement", (r"\bfibre cement\b",)),
    ],
    "material": [
        ("316 stainless steel", (r"\b316(?:\s*stainless|\s*ss)?\b",)),
        ("304 stainless steel", (r"\b304(?:\s*stainless|\s*ss)?\b",)),
        ("stainless steel", (r"\bstainless\b",)),
        ("steel", (r"\bsteel\b",)),
    ],
    "finish": [
        ("gold zinc plate", (r"\bgold zinc(?: plate| plated)?\b", r"\bgzp\b")),
        ("zinc plated", (r"\bbzp\b", r"\bzinc(?: plate| plated)?\b")),
        ("galvanised", (r"\bgal(?:v(?:anised|anized)?)?\b",)),
        ("class 3", (r"\bclass\s*3\b",)),
        ("class 4", (r"\bclass\s*4\b",)),
        ("C5", (r"\bc5\b", r"\bcat\s*5\b")),
        ("ceramic coat", (r"\bceramic\b",)),
        ("plain", (r"\bplain(?:\s*-\s*no paint)?\b",)),
        ("painted", (r"\bpainted\b", r"\bcolorbond\b")),
    ],
    "head_type": [
        ("double bugle stepped head", (r"\bdouble bugle stepped head\b",)),
        ("bugle head", (r"\bbugle head\b",)),
        ("roofing hex head with washer", (r"\broofing hex head\b", r"\bhex head w/? washer\b")),
        ("hex head", (r"\bhex head\b",)),
        ("wafer button head", (r"\bwafer button head\b",)),
        ("wafer head", (r"\bwafer head\b",)),
        ("button head", (r"\bbutton head\b",)),
        ("flat head", (r"\bflat head\b",)),
        ("pan head", (r"\bpanhead\b", r"\bpan head\b")),
        ("countersunk", (r"\bcountersunk\b", r"\bcsk\b")),
        ("mushroom head", (r"\bmushroom head\b",)),
    ],
    "drive_type": [
        ('5/16"', (r'5/16"', r"\b5/16\b")),
        ('3/8"', (r'3/8"', r"\b3/8\b")),
        ("PH2", (r"\bph2\b",)),
        ("Phillips", (r"\bphillips\b",)),
        ("Torx", (r"\btorx\b",)),
        ("Square drive", (r"\bsquare drive\b",)),
        ("Hex", (r"\bhex\b",)),
    ],
    "thread_type": [
        ("fine thread", (r"\bfine thread\b",)),
        ("coarse thread", (r"\bcoarse thread\b",)),
        ("shark tooth", (r"\bshark'?s tooth\b",)),
        ("reverse thread", (r"\breverse thread\b",)),
    ],
    "point_type": [
        ("type 17", (r"\btype\s*17\b",)),
        ("tek metal self drill", (r"\btek\b", r"\bself drill(?:ing)?\b")),
        ("needle point", (r"\bneedle point\b",)),
        ("wing tip", (r"\bwing tip\b",)),
        ("zip point", (r"\bzip\b",)),
        ("javelin point", (r"\bjavelin\b",)),
        ("hyper tek", (r"\bhyper tek\b",)),
    ],
    "brand": [
        ("Razr", (r"\brazr\b",)),
        ("Scrooz", (r"\bscrooz\b",)),
        ("BattenFix", (r"\bbattenfix\b",)),
        ("FibreFix", (r"\bfibrefix\b",)),
        ("BlackStrip", (r"\bblackstrip\b",)),
        ("Screw Armour", (r"\bscrew armour\b",)),
    ],
}


@dataclass(slots=True)
class PackInfo:
    pack_text_raw: str = ""
    pack_type: str = ""
    pack_qty: int | None = None
    units_per_pack: int | None = None


def normalize_price(text: str | None) -> float | None:
    if not text:
        return None
    match = PRICE_PATTERN.search(text)
    if not match:
        return None
    return float(match.group(1).replace(",", ""))


def extract_pack_info(text: str | None) -> PackInfo:
    normalized = normalize_whitespace(text)
    if not normalized:
        return PackInfo()

    for pattern, canonical_type in PACK_PATTERNS:
        match = pattern.search(normalized)
        if not match:
            continue
        groups = match.groups()
        qty = None
        if len(groups) > 1 and groups[1]:
            qty = int(groups[1])
        return PackInfo(
            pack_text_raw=normalize_whitespace(match.group(0)),
            pack_type=canonical_type,
            pack_qty=qty,
            units_per_pack=qty,
        )
    return PackInfo()


def _extract_dimension_parts(text: str) -> tuple[str, float | None, float | None]:
    match = DIMENSION_PATTERN.search(text)
    if not match:
        return "", None, None

    diameter_token = match.group("diameter")
    length = float(match.group("length"))
    gauge = ""
    diameter_mm: float | None = None
    lowered = diameter_token.lower()
    if lowered.endswith("g"):
        gauge = lowered
    elif lowered.startswith("m"):
        gauge = diameter_token.upper()
        try:
            diameter_mm = float(lowered[1:])
        except ValueError:
            diameter_mm = None
    elif lowered.endswith("mm"):
        diameter_mm = float(lowered.removesuffix("mm"))
    return gauge, diameter_mm, length


def _first_keyword_match(field_name: str, text: str) -> tuple[str, list[str]]:
    matches: list[str] = []
    for normalized_value, patterns in KEYWORD_GROUPS[field_name]:
        if any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns):
            matches.append(normalized_value)
    if not matches:
        return "", []
    distinct_matches = list(dict.fromkeys(matches))
    warnings: list[str] = []
    if len(distinct_matches) > 1:
        warnings.append(f"{field_name}: multiple matches {', '.join(distinct_matches)}")
    return distinct_matches[0], warnings


def _prefer_raw_detail(current_value: str, raw_detail: str | None) -> str:
    detail = normalize_whitespace(raw_detail)
    if detail and not current_value:
        return detail
    return current_value


def parse_product_row(row: dict[str, object]) -> dict[str, object]:
    title = normalize_whitespace(str(row.get("product_title_raw", "")))
    source_category = normalize_whitespace(str(row.get("source_category", "")))
    source_subcategory = normalize_whitespace(str(row.get("source_subcategory", "")))
    context = " ".join(
        value
        for value in (
            title,
            source_subcategory,
            source_category,
            str(row.get("detail_description_raw", "") or ""),
            str(row.get("detail_material_raw", "") or ""),
            str(row.get("detail_finish_raw", "") or ""),
            str(row.get("detail_head_type_raw", "") or ""),
            str(row.get("detail_drive_type_raw", "") or ""),
            str(row.get("detail_thread_type_raw", "") or ""),
            str(row.get("detail_point_type_raw", "") or ""),
            str(row.get("detail_brand_raw", "") or ""),
        )
        if normalize_whitespace(value)
    )

    pack_info = extract_pack_info(str(row.get("pack_text_raw") or title))
    gauge, diameter_mm, length_mm = _extract_dimension_parts(context)
    warnings: list[str] = []

    parsed: dict[str, object] = {
        "screw_type": "",
        "application": "",
        "gauge": gauge,
        "diameter_mm": diameter_mm,
        "length_mm": length_mm,
        "material": "",
        "finish": "",
        "head_type": "",
        "drive_type": "",
        "thread_type": "",
        "point_type": "",
        "brand": "",
        "pack_type": pack_info.pack_type,
        "pack_qty": pack_info.pack_qty,
        "units_per_pack": pack_info.units_per_pack,
        "notes_parse_warnings": "",
    }

    for field_name in (
        "screw_type",
        "application",
        "material",
        "finish",
        "head_type",
        "drive_type",
        "thread_type",
        "point_type",
        "brand",
    ):
        value, field_warnings = _first_keyword_match(field_name, context)
        parsed[field_name] = value
        warnings.extend(field_warnings)

    parsed["material"] = _prefer_raw_detail(parsed["material"], str(row.get("detail_material_raw", "")))
    parsed["finish"] = _prefer_raw_detail(parsed["finish"], str(row.get("detail_finish_raw", "")))
    parsed["head_type"] = _prefer_raw_detail(parsed["head_type"], str(row.get("detail_head_type_raw", "")))
    parsed["drive_type"] = _prefer_raw_detail(
        parsed["drive_type"], str(row.get("detail_drive_type_raw", ""))
    )
    parsed["thread_type"] = _prefer_raw_detail(
        parsed["thread_type"], str(row.get("detail_thread_type_raw", ""))
    )
    parsed["point_type"] = _prefer_raw_detail(
        parsed["point_type"], str(row.get("detail_point_type_raw", ""))
    )
    parsed["brand"] = _prefer_raw_detail(parsed["brand"], str(row.get("detail_brand_raw", "")))

    if not parsed["screw_type"] and source_subcategory:
        parsed["screw_type"] = source_subcategory.rstrip("s")
    if not parsed["application"] and source_category:
        source_lower = source_category.lower()
        if "screw" not in source_lower:
            parsed["application"] = source_category

    if not row.get("price_aud"):
        parsed_price = normalize_price(str(row.get("price_text_raw", "")))
        row["price_aud"] = parsed_price

    if not pack_info.pack_text_raw and title:
        warnings.append("pack: no pack quantity detected")

    parsed["notes_parse_warnings"] = "; ".join(dict.fromkeys(warnings))
    return parsed

