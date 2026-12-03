"""Journal of Machine Learning Research (jmlr.org). Open; publishes continuously, one volume per
year (v26 = 2025). params: volume = 26. Abstracts fetched per paper, only for new papers."""
import re

from ..http import get

CHECK = dict(series="JMLR", year=2025, params={"volume": 26, "abstracts": False}, min_papers=100)
BASE = "https://jmlr.org"


def parse(page, series, year, volume):
    """Entries are <dt>title</dt><dd><b><i>authors</i></b>; ... [abs][pdf] — JMLR never closes <dd>,
    so split on <dt> rather than matching whole entries (a full-entry regex backtracks forever)."""
    from . import clean
    for chunk in page.split("<dt>")[1:]:
        title, _, rest = chunk.partition("</dt>")
        authors = re.search(r"<b><i>(.*?)</i></b>", rest[:3000], re.S)
        absu = re.search(r"href='(/papers/v\d+/[^']+)\.html'", rest[:3000])
        pdf = re.search(r"href='(/papers/volume\d+/[^']+\.pdf)'", rest[:3000])
        if not absu:
            continue
        pid = absu.group(1).rsplit("/", 1)[-1]
        yield {
            "id": f"jmlr:v{volume}/{pid}", "source": "jmlr", "venue": series, "year": year,
            "title": clean(title), "authors": clean(authors.group(1)) if authors else None,
            "url": BASE + absu.group(1) + ".html", "pdf_url": BASE + pdf.group(1) if pdf else None,
        }


def parse_abstract(page):
    from . import clean
    m = re.search(r'<p class="abstract">(.*?)</p>', page, re.S)
    return clean(m.group(1)) if m else None


def fetch(series, year, params, known=frozenset()):
    v = params["volume"]
    for p in parse(get(f"{BASE}/papers/v{v}/", delay=1).text, series, year, v):
        if params.get("abstracts", True) and p["id"] not in known:
            p["abstract"] = parse_abstract(get(p["url"], delay=1).text)
        yield p
