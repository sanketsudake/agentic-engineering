"""Compare the PDF's clickable annotations with the links in its rendered HTML."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from pypdf import PdfReader


class LinkTargets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f"duplicate HTML id: {attrs['id']}")
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.add(attrs["href"])


def check_pdf_links(pdf_path, html):
    expected = LinkTargets()
    expected.feed(html)
    reader = PdfReader(pdf_path)
    named = reader.named_destinations
    seen = set()
    count = 0
    for number, page in enumerate(reader.pages, 1):
        for ref in page.get("/Annots", []):
            link = ref.get_object()
            if link.get("/Subtype") != "/Link":
                continue
            count += 1
            if "/Dest" in link:
                name = link["/Dest"]
                target = named.get(name)
                target_page = reader.get_destination_page_number(target) if target else None
                if name not in expected.ids or target_page is None or not 0 <= target_page < len(reader.pages):
                    raise ValueError(f"{pdf_path}, page {number}: invalid PDF destination {name!r}")
                seen.add("#" + name)
            else:
                action = link.get("/A", {})
                href = action.get("/URI", "")
                url = urlsplit(href)
                if action.get("/S") != "/URI" or not (
                    (url.scheme in ("https", "http") and url.hostname) or (url.scheme == "mailto" and url.path)
                ):
                    raise ValueError(f"{pdf_path}, page {number}: invalid external action {action}")
                seen.add(href)
    if seen != expected.hrefs:
        raise ValueError(f"{pdf_path}: PDF and HTML destinations differ: {sorted(seen ^ expected.hrefs)}")
    print(f"{Path(pdf_path).name}: checked {count} link annotations, {len(seen)} distinct destinations")
