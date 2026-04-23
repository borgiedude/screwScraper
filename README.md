# screwScraper

Scrapes screw products from the Scrooz screws section, normalizes common buyer-facing attributes, and exports clean CSV/XLSX spreadsheets for sorting and filtering.

## Brief Plan
1. Discover leaf screw category pages under `https://www.scrooz.com.au/screws/`.
2. Paginate each listing with ordinary HTTP first, using retries, rate limiting, and optional local HTML caching.
3. Extract raw product rows and optionally enrich them from product detail pages.
4. Parse conservative normalized fields from titles and page data.
5. Export a buyer-friendly CSV and XLSX with filters and frozen headers.

## Architecture
- `src/scrooz_screws/http.py`: shared fetchers, retries, timeouts, rate limiting, cache, challenge detection.
- `src/scrooz_screws/discovery.py`: discovers top-level screw categories and resolves leaf pages to scrape.
- `src/scrooz_screws/scraper.py`: paginates listing pages, extracts product rows, and optionally enriches from detail pages.
- `src/scrooz_screws/parsing.py`: regex/rule-based normalization for dimensions, pack sizes, price, materials, finishes, and related attributes.
- `src/scrooz_screws/exporter.py`: writes CSV and XLSX with frozen headers, autofilter, and basic formatting.
- `src/scrooz_screws/__main__.py`: package entry point so `python3 -m scrooz_screws` runs the app directly.
- `src/scrooz_screws/cli.py`: CLI command parser for `discover-categories`, `scrape`, `parse`, `export`, and `all`.

## Install
Use Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .[dev]
```

If your environment does not have `venv`/`pip` available by default, install the OS packages first or use your preferred Python environment manager.

Optional browser fallback for Cloudflare or JavaScript barriers:

```bash
python3 -m pip install -e .[dev,browser]
playwright install chromium
```

## Run
Default full pipeline:

```bash
python3 -m scrooz_screws
```

Useful variants:

```bash
python3 -m scrooz_screws discover-categories
python3 -m scrooz_screws scrape
python3 -m scrooz_screws parse
python3 -m scrooz_screws export
python3 -m scrooz_screws --no-detail-pages
python3 -m scrooz_screws --fetch-mode playwright
```

Default outputs:
- `outputs/discovered_categories.json`
- `outputs/scraped_products.jsonl`
- `outputs/parsed_products.jsonl`
- `outputs/scrooz_screws.csv`
- `outputs/scrooz_screws.xlsx`

## CLI Notes
- The scraper reuses a single session, applies retry/backoff, and waits between requests.
- HTML can be cached locally under `.cache/scrooz_screws/`.
- `scrape` is resumable in a practical sense: it appends new raw rows and skips already-seen `(product_url, source_category, source_subcategory)` combinations.
- Running `python3 -m scrooz_screws` with no subcommand automatically uses the `all` pipeline.

## Output Schema
Raw/source columns:
- `source_category`
- `source_subcategory`
- `listing_url`
- `listing_page_num`
- `product_title_raw`
- `product_url`
- `sku_or_product_code`
- `price_text_raw`
- `price_aud`
- `availability_raw`
- `pack_text_raw`
- `detail_brand_raw`
- `detail_material_raw`
- `detail_finish_raw`
- `detail_head_type_raw`
- `detail_drive_type_raw`
- `detail_thread_type_raw`
- `detail_point_type_raw`
- `detail_description_raw`

Parsed columns:
- `screw_type`
- `application`
- `gauge`
- `diameter_mm`
- `length_mm`
- `material`
- `finish`
- `head_type`
- `drive_type`
- `thread_type`
- `point_type`
- `brand`
- `pack_type`
- `pack_qty`
- `units_per_pack`
- `notes_parse_warnings`

## Parsing Rules
The first version deliberately stays conservative:
- It extracts common size patterns such as `10g x 65mm`, `14g x 50mm`, and `M6 x 50mm`.
- It extracts pack patterns such as `Box 250`, `Carton 1000`, `CTN 4000`, `Bundle 2000pc`, and `pk 100`.
- It maps explicit title/detail keywords for material, finish, head, drive, thread, point, and brand.
- It leaves normalized fields blank when the source text is ambiguous.

## Tests
Run the test suite:

```bash
python3 -m pytest
```

Current test coverage includes:
- title parsing from representative sample titles
- price normalization
- pack quantity extraction
- HTML fixture parsing for category discovery, listing extraction, detail extraction, and export

## Known Limitations
- From some environments the live site presents a Cloudflare challenge page. The HTTP fetcher detects that case and exits clearly; use the optional Playwright path if needed.
- Selector heuristics are intentionally centralized and conservative, but they still depend on the site continuing to expose product links and pricing in the HTML.
- Category discovery assumes screw taxonomy pages live under `/screws/` and that listing pagination uses `?pgnum=`.
- Product detail enrichment is best-effort and tolerant of missing fields; some attributes may only be available in the title.

## Responsible Use
Before running larger scrapes, review and respect Scrooz’s terms of use, robots policy, and any applicable rate-limit expectations. This project uses modest defaults, but the operator is still responsible for compliant use.
