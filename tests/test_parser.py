"""Offline tests for HTML parsing and link normalization."""

from web_info_extractor import PageInfo, parse_html


def test_extracts_title_and_unique_links_in_first_seen_order() -> None:
    html = """
    <html>
      <head><title>  Example Page  </title></head>
      <body>
        <a href="/docs">Documentation</a>
        <a href="https://example.com/about">About</a>
        <a href="/docs">Documentation again</a>
      </body>
    </html>
    """

    page = parse_html(html, "https://example.com/")

    assert page == PageInfo(
        title="Example Page",
        links=["https://example.com/docs", "https://example.com/about"],
    )
    assert page.link_count == 2


def test_missing_title_returns_empty_string() -> None:
    html = '<html><body><a href="guide.html">Guide</a></body></html>'

    page = parse_html(html, "https://docs.example.com/reference/index.html")

    assert page.title == ""
    assert page.links == ["https://docs.example.com/reference/guide.html"]


def test_no_links_returns_empty_list() -> None:
    page = parse_html(
        "<html><head><title>Empty</title></head></html>", "https://x.test"
    )

    assert page.title == "Empty"
    assert page.links == []
    assert page.link_count == 0


def test_filters_invalid_non_http_and_duplicate_resolved_links() -> None:
    html = """
    <a>missing href</a>
    <a href="   ">blank href</a>
    <a href="mailto:user@example.com">mail</a>
    <a href="javascript:void(0)">script</a>
    <a href="ftp://files.example.com/a">ftp</a>
    <a href="http://">no host</a>
    <a href="/docs">relative</a>
    <a href="https://example.com/docs">same absolute URL</a>
    <a href="//cdn.example.com/a">protocol relative</a>
    <a href="  https://EXAMPLE.com/About  ">absolute with spaces</a>
    <a href="?page=2">query</a>
    """

    page = parse_html(html, "https://example.com/")

    assert page.links == [
        "https://example.com/docs",
        "https://cdn.example.com/a",
        "https://EXAMPLE.com/About",
        "https://example.com/?page=2",
    ]
    assert page.link_count == 4
