from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .exceptions import BotChallengeError, ScroozScraperError
from .logging_utils import configure_logging
from .pipeline import run_all, run_discover, run_export, run_parse, run_scrape

COMMAND_NAMES = {"discover-categories", "scrape", "parse", "export", "all"}


def _shared_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/scrooz_screws"))
    parser.add_argument("--fetch-mode", choices=("http", "playwright"), default="http")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--rate-limit", type=float, default=1.0)
    parser.add_argument("--max-pages", type=int, default=100)
    parser.add_argument("--force-refresh", action="store_true")
    parser.add_argument("--no-resume", dest="resume", action="store_false")
    parser.add_argument("--no-detail-pages", dest="enrich_details", action="store_false")
    parser.add_argument("--log-level", default="INFO")
    parser.set_defaults(resume=True, enrich_details=True)
    return parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scrooz-screws",
        description="Scrape Scrooz screw products and export normalized spreadsheets.",
    )
    shared = _shared_parser()
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("discover-categories", parents=[shared], help="Discover leaf category URLs")
    subparsers.add_parser("scrape", parents=[shared], help="Scrape listing and detail pages")
    subparsers.add_parser("parse", parents=[shared], help="Parse normalized attributes")
    subparsers.add_parser("export", parents=[shared], help="Write CSV and XLSX exports")
    subparsers.add_parser("all", parents=[shared], help="Run the full pipeline")

    return parser


def normalize_argv(argv: list[str] | None = None) -> list[str]:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in COMMAND_NAMES:
        return ["all", *args]
    return args


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(normalize_argv(argv))

    configure_logging(args.log_level)
    logger = logging.getLogger(__name__)

    try:
        if args.command == "discover-categories":
            categories = run_discover(args)
            logger.info("Discovered %s categories", len(categories))
        elif args.command == "scrape":
            rows = run_scrape(args)
            logger.info("Scraped %s rows", len(rows))
        elif args.command == "parse":
            rows = run_parse(args)
            logger.info("Parsed %s rows", len(rows))
        elif args.command == "export":
            rows = run_export(args)
            logger.info("Exported %s rows", len(rows))
        else:
            rows = run_all(args)
            logger.info("Completed full pipeline with %s rows", len(rows))
    except BotChallengeError as exc:
        logger.error("%s", exc)
        return 2
    except ScroozScraperError as exc:
        logger.error("%s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
