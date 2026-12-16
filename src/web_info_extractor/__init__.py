"""Public API for web-info-extractor."""

from web_info_extractor.cli import main
from web_info_extractor.extractor import FetchError, WebInfoExtractor
from web_info_extractor.parser import PageInfo, parse_html

__all__ = ["FetchError", "PageInfo", "WebInfoExtractor", "main", "parse_html"]
