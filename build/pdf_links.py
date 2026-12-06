"""Resolve a manuscript link against its source file before PDF pagination."""
from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit

WEBSITE = "https://ssudake.com"


def pdf_href(href: str, source: Path, destinations: dict, root: Path) -> str:
    url = urlsplit(href)
    if url.scheme in ("https", "http", "mailto"):
        return href
    if url.scheme:
        raise ValueError(f"{source}: unsupported link {href!r}")
    if url.netloc:
        return "https:" + href
    if url.path.startswith("/"):
        return WEBSITE + href

    target = (source.parent / unquote(url.path)).resolve() if url.path else source
    if not target.is_relative_to(root) or not target.exists():
        raise ValueError(f"{source}: missing repository target {href!r}")
    if target in destinations:
        fragment = unquote(url.fragment)
        if fragment not in destinations[target]:
            raise ValueError(f"{source}: missing heading in {href!r}")
        return "#" + destinations[target][fragment]
    kind = "tree" if target.is_dir() else "blob"
    path = quote(target.relative_to(root).as_posix(), safe="/")
    return urlunsplit(("https", "github.com", f"/sanketsudake/agentic-engineering/{kind}/main/{path}",
                       url.query, url.fragment))


def rewrite_links(html: str, source: Path, destinations: dict, root: Path) -> str:
    def replace(match):
        href = pdf_href(unescape(match[3]), source, destinations, root)
        return match[1] + 'href="' + escape(href, quote=True) + '"'
    return re.sub(r"""(<a\b[^>]*?\s)href=(["'])(.*?)\2""", replace, html, flags=re.S)
