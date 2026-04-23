from __future__ import annotations

import re

ROOT_CATEGORY_LINK_SELECTORS = (
    "main a[href^='/screws/']",
    "article a[href^='/screws/']",
    ".page a[href^='/screws/']",
    "a[href^='/screws/']",
)

CHILD_CATEGORY_LINK_SELECTORS = ROOT_CATEGORY_LINK_SELECTORS

PRODUCT_CONTAINER_SELECTORS = (
    "[data-product-id]",
    "[itemtype*='Product']",
    ".product",
    ".ProductList-item",
    ".card",
    "li",
    "article",
    "div",
)

PRODUCT_LINK_SELECTORS = ("a[href]",)

IGNORED_LINK_TEXT = {
    "here",
    "show me pictures",
    "show me the full range",
    "top",
    "sign in",
    "menu",
    "search",
    "call us",
}

SCREW_KEYWORDS = (
    "screw",
    "screws",
    "tek",
    "bugle",
    "decking",
    "roofing",
    "battens",
    "batten",
    "wafer",
    "coach",
    "collated",
    "tapping",
)

PRICE_PATTERN = re.compile(r"\$[\d,]+(?:\.\d{2})?")
AVAILABILITY_PATTERN = re.compile(
    r"\b(?:in stock|out of stock|back soon|backorder|pre-order|preorder|low stock)\b",
    re.IGNORECASE,
)
CHALLENGE_MARKERS = (
    "Just a moment...",
    "Enable JavaScript and cookies to continue",
    "/cdn-cgi/challenge-platform/",
)

DETAIL_LABEL_ALIASES = {
    "sku_or_product_code": ("product code", "sku", "product sku", "code"),
    "detail_brand_raw": ("brand",),
    "detail_material_raw": ("material",),
    "detail_finish_raw": ("finish", "coating"),
    "detail_head_type_raw": ("head", "head type"),
    "detail_drive_type_raw": ("driver", "drive", "driver type", "drive type"),
    "detail_thread_type_raw": ("thread", "thread type"),
    "detail_point_type_raw": ("point", "point type"),
}

