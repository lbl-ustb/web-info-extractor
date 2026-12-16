"""Offline tests for HTTP fetching using fake requests objects."""

from typing import Any

import pytest
import requests

from web_info_extractor import FetchError, PageInfo, WebInfoExtractor


class FakeResponse:
    def __init__(self, text: str = "", error: Exception | None = None) -> None:
        self.text = text
        self._error = error

    def raise_for_status(self) -> None:
        if self._error is not None:
            raise self._error


class FakeSession:
    def __init__(
        self,
        response: FakeResponse | None = None,
        error: Exception | None = None,
    ) -> None:
        self.response = response or FakeResponse()
        self.error = error
        self.calls: list[dict[str, Any]] = []

    def get(self, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append({"url": url, **kwargs})
        if self.error is not None:
            raise self.error
        return self.response


def test_extract_uses_session_timeout_and_headers() -> None:
    html = '<title>Fake</title><a href="/one">One</a><a href="/one">Again</a>'
    session = FakeSession(FakeResponse(html))
    extractor = WebInfoExtractor(timeout=3.5, session=session)  # type: ignore[arg-type]

    page = extractor.extract("https://example.com/page")

    assert page == PageInfo("Fake", ["https://example.com/one"])
    assert len(session.calls) == 1
    call = session.calls[0]
    assert call["url"] == "https://example.com/page"
    assert call["timeout"] == 3.5
    assert call["headers"]["User-Agent"] == "web-info-extractor/0.1.0"


@pytest.mark.parametrize(
    "error",
    [requests.Timeout("timed out"), requests.ConnectionError("refused")],
)
def test_request_exceptions_become_fetch_error(error: Exception) -> None:
    session = FakeSession(error=error)
    extractor = WebInfoExtractor(session=session)  # type: ignore[arg-type]

    with pytest.raises(FetchError, match="Failed to fetch") as exc_info:
        extractor.fetch("https://example.com/")

    assert exc_info.value.__cause__ is error
    assert session.calls[0]["timeout"] == 10.0


def test_non_success_status_becomes_fetch_error() -> None:
    error = requests.HTTPError("404 Client Error")
    session = FakeSession(FakeResponse(error=error))
    extractor = WebInfoExtractor(session=session)  # type: ignore[arg-type]

    with pytest.raises(FetchError, match="404 Client Error") as exc_info:
        extractor.extract("https://example.com/missing")

    assert exc_info.value.__cause__ is error


@pytest.mark.parametrize("url", ["example.com", "ftp://example.com/file", "http://"])
def test_invalid_urls_are_rejected_before_request(url: str) -> None:
    session = FakeSession()
    extractor = WebInfoExtractor(session=session)  # type: ignore[arg-type]

    with pytest.raises(FetchError, match="Invalid HTTP"):
        extractor.fetch(url)

    assert session.calls == []


@pytest.mark.parametrize("timeout", [0, -1.5])
def test_non_positive_timeout_is_rejected(timeout: float) -> None:
    with pytest.raises(ValueError, match="greater than zero"):
        WebInfoExtractor(timeout=timeout)


def test_default_session_is_created() -> None:
    extractor = WebInfoExtractor()

    assert isinstance(extractor._session, requests.Session)
