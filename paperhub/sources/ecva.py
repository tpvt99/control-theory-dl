"""ECCV via ecva.net (one page lists every ECCV year). Open; no abstracts on the index."""
import re

from ..http import get

CHECK = dict(series="ECCV", year=2024, params={}, min_papers=2000)
BASE = "https://www.ecva.net/"


def parse(page, series, year):
    from . import clean
    tag = f"eccv_{year}"
    for chunk in page.split('<dt class="ptitle">')[1:]:
        if tag not in chunk:
            continue
        m = re.search(r"<a href=['\"]?([^'\" >]+\.php)['\"]?>(.*?)</a>", chunk, re.S)
        if not m:
            continue
        href = m.group(1)
        dd = re.search(r"</dt>\s*<dd>(.*?)</dd>", chunk, re.S)
        pdf = re.search(r"href=['\"]([^'\"]+/papers/\d+\.pdf)['\"]", chunk)
        num = href.rsplit("/", 1)[-1].split("_")[0]
        yield {
            "id": f"ecva:{tag}/{num}", "source": "ecva", "venue": series, "year": year,
            "title": clean(m.group(2)), "authors": clean(dd.group(1).replace("*", "")) if dd else None,
            "url": BASE + href, "pdf_url": BASE + pdf.group(1) if pdf else None,
        }


def fetch(series, year, params, known=frozenset()):
    yield from parse(get(f"{BASE}papers.php", delay=1).text, series, year)


def parse_abstract(page):
    """Per-paper page: <div id="abstract"> "…" then the 'Related Material' heading (div never closed)."""
    from . import clean
    m = re.search(r'<div id="abstract">(.*?)(?:<font size="5">|</div>)', page, re.S)
    a = clean(m.group(1)) if m else None
    return a.strip('"\u201c\u201d ') or None if a else None
