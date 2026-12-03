"""CVF Open Access (CVPR, ICCV, WACV). Static HTML, fully open. No abstracts on the index page."""
import re

from ..http import get

CHECK = dict(series="WACV", year=2026, params={}, min_papers=500)
BASE = "https://openaccess.thecvf.com"


def parse(page, series, year):
    from . import clean
    conf = f"{series}{year}"
    for chunk in page.split('<dt class="ptitle">')[1:]:
        m = re.search(r'<a href="(/content/[^"]+\.html)">(.*?)</a>', chunk, re.S)
        if not m:
            continue
        href = m.group(1)
        pdf = re.search(r'href="(/content/[^"]+_paper\.pdf)"', chunk)
        authors = re.findall(r'name="query_author" value="([^"]+)"', chunk)
        slug = href.rsplit("/", 1)[-1].removesuffix(".html")
        yield {
            "id": f"cvf:{conf}/{slug}", "source": "cvf", "venue": series, "year": year,
            "title": clean(m.group(2)), "authors": clean(", ".join(authors)),
            "url": BASE + href, "pdf_url": BASE + pdf.group(1) if pdf else None,
        }


def fetch(series, year, params, known=frozenset()):
    yield from parse(get(f"{BASE}/{series}{year}?day=all", delay=1).text, series, year)


def parse_abstract(page):
    """Per-paper page: <div id="abstract"> ... </div>"""
    from . import clean
    m = re.search(r'<div id="abstract">(.*?)</div>', page, re.S)
    return clean(m.group(1)) if m else None
