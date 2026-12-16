"""Offline end-to-end tests for CLI formatting and error handling."""

import runpy
import sys

import pytest

from web_info_extractor import FetchError, PageInfo, main
from web_info_extractor.cli import format_page


class StubExtractor:
    def __init__(self, page: PageInfo | None = None, error: Exception | None = None):
        self.page = page or PageInfo(title="", links=[])
        self.error = error
        self.urls: list[str] = []

    def extract(self, url: str) -> PageInfo:
        self.urls.append(url)
        if self.error is not None:
            raise self.error
        return self.page


def test_format_page_with_links() -> None:
    page = PageInfo("Example", ["https://example.com/a", "https://example.com/b"])

    assert format_page(page) == (
        "Title: Example\nLinks: 2\n"
        "- https://example.com/a\n"
        "- https://example.com/b"
    )


def test_format_page_without_title_or_links() -> None:
    assert format_page(PageInfo("", [])) == "Title: \nLinks: 0"


def test_main_prints_extracted_information(capsys: pytest.CaptureFixture[str]) -> None:
    stub = StubExtractor(PageInfo("Demo", ["https://example.com/docs"]))

    assert main(["https://example.com/"], extractor=stub) == 0  # type: ignore[arg-type]

    captured = capsys.readouterr()
    assert captured.out == "Title: Demo\nLinks: 1\n- https://example.com/docs\n"
    assert captured.err == ""
    assert stub.urls == ["https://example.com/"]


def test_main_reports_fetch_error(capsys: pytest.CaptureFixture[str]) -> None:
    stub = StubExtractor(error=FetchError("network failed"))

    assert main(["https://example.com/"], extractor=stub) == 1  # type: ignore[arg-type]

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Error: network failed\n"


def test_main_reports_invalid_timeout(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--timeout", "0", "https://example.com/"]) == 1

    assert capsys.readouterr().err == "Error: timeout must be greater than zero\n"


def test_package_module_entrypoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "--help"])

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module("web_info_extractor", run_name="__main__")

    assert exc_info.value.code == 0
