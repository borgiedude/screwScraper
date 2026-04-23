# Repository Instructions

## Purpose
- Build and maintain a small Python scraper that discovers Scrooz screw categories, scrapes screw product listings, normalizes product attributes, and exports buyer-friendly spreadsheets.

## Working Rules
- Keep the default implementation plain-HTTP-first with HTML parsing.
- Treat browser automation as an optional fallback for Cloudflare or JavaScript barriers, not the primary path.
- Keep selectors and DOM assumptions centralized in `src/scrooz_screws/selectors.py`.
- Keep title and attribute normalization logic centralized in `src/scrooz_screws/parsing.py`.
- Preserve raw scraped values alongside normalized columns. Do not replace raw fields with parsed guesses.
- Prefer leaf-category scraping to reduce duplicate products across parent category pages.
- Use local HTML fixtures for parser tests. Do not make live-network access part of the test suite.
- If the site structure changes, update selector heuristics and fixtures together.

## Expected Commands
- Install: `python3 -m pip install -e .[dev]`
- Default run: `python3 -m scrooz_screws.cli all`
- Tests: `python3 -m pytest`

## Output Conventions
- Intermediate files live in `outputs/`.
- Final exports are `outputs/scrooz_screws.csv` and `outputs/scrooz_screws.xlsx`.
- Cached HTML should live under `.cache/scrooz_screws/` by default.

## Implementation Notes
- Detect and surface Cloudflare challenge pages clearly.
- Use conservative parsing. Leave normalized fields blank when uncertain.
- Do not introduce heavy architecture or distributed crawling features.

