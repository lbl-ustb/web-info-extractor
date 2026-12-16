"""HTML parsing helpers for extracting a title and unique HTTP(S) links."""

from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup


@dataclass(frozen=True, slots=True)
class PageInfo:
    """Information extracted from one HTML page."""

    title: str
    links: list[str]

    @property
    def link_count(self) -> int:
        """Return the number of unique links."""
        return len(self.links)


def parse_html(html: str, base_url: str) -> PageInfo:
    """Extract the title and unique absolute HTTP(S) links from HTML."""
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag is not None else ""

    links: list[str] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a"):
        raw_href = anchor.get("href")
        if not isinstance(raw_href, str) or not raw_href.strip():
            continue
        absolute_url = urljoin(base_url, raw_href.strip())
        parsed = urlparse(absolute_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            continue
        if absolute_url not in seen:
            seen.add(absolute_url)
            links.append(absolute_url)

    return PageInfo(title=title, links=links)
