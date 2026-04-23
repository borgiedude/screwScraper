from __future__ import annotations

from scrooz_screws import __main__
from scrooz_screws.cli import normalize_argv


def test_package_main_delegates_to_cli(monkeypatch) -> None:
    captured: list[list[str] | None] = []

    def fake_cli_main(argv: list[str] | None = None) -> int:
        captured.append(argv)
        return 123

    monkeypatch.setattr(__main__, "cli_main", fake_cli_main)

    result = __main__.main(["scrape", "--no-detail-pages"])

    assert result == 123
    assert captured == [["scrape", "--no-detail-pages"]]


def test_normalize_argv_defaults_to_all() -> None:
    assert normalize_argv([]) == ["all"]
    assert normalize_argv(["--no-detail-pages"]) == ["all", "--no-detail-pages"]
    assert normalize_argv(["discover-categories"]) == ["discover-categories"]
