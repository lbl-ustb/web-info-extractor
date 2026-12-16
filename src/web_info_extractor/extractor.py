"""HTTP fetching and page extraction orchestration."""

from urllib.parse import urlparse

import requests

from web_info_extractor.parser import PageInfo, parse_html

DEFAULT_TIMEOUT = 10.0
USER_AGENT = "web-info-extractor/0.1.0"


class FetchError(RuntimeError):
    """Raised when a page cannot be fetched or the URL is invalid."""


class WebInfoExtractor:
    """Fetch web pages with requests and extract their information."""

    def __init__(
        self,
        timeout: float = DEFAULT_TIMEOUT,
        session: requests.Session | None = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero")
        self.timeout = timeout
        self._session = session if session is not None else requests.Session()

    def fetch(self, url: str) -> str:
        """Download a page, converting request failures into FetchError."""
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise FetchError(f"Invalid HTTP(S) URL: {url}")
        try:
            response = self._session.get(
                url,
                timeout=self.timeout,
                headers={"User-Agent": USER_AGENT},
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise FetchError(f"Failed to fetch {url}: {exc}") from exc
        return response.text

    def extract(self, url: str) -> PageInfo:
        """Fetch a URL and extract its title and unique HTTP(S) links."""
        return parse_html(self.fetch(url), base_url=url)
