"""Command-line interface for the web information extractor."""

import argparse
import sys
from collections.abc import Sequence

from web_info_extractor.extractor import DEFAULT_TIMEOUT, FetchError, WebInfoExtractor
from web_info_extractor.parser import PageInfo


def format_page(page: PageInfo) -> str:
    """Format extracted page information for terminal output."""
    lines = [f"Title: {page.title}", f"Links: {page.link_count}"]
    lines.extend(f"- {link}" for link in page.links)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="web-info-extractor",
        description="Extract a page title and unique HTTP(S) links from a URL.",
    )
    parser.add_argument("url", help="HTTP or HTTPS page URL to inspect")
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"request timeout in seconds (default: {DEFAULT_TIMEOUT:g})",
    )
    return parser


def main(
    argv: Sequence[str] | None = None,
    extractor: WebInfoExtractor | None = None,
) -> int:
    """Run the CLI and return a process exit code."""
    args = build_parser().parse_args(argv)
    try:
        client = extractor if extractor is not None else WebInfoExtractor(args.timeout)
        page = client.extract(args.url)
    except (FetchError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(format_page(page))
    return 0
