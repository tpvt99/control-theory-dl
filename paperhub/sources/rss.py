"""Robotics: Science and Systems (roboticsproceedings.org). Open. params: number = "rss21".
Abstracts are on per-paper pages (~150 papers/year), fetched only for papers not already known."""
import re

from ..http import get

CHECK = dict(series="RSS", year=2025, params={"number": "rss21", "abstracts": False}, min_papers=100)
BASE = "https://www.roboticsproceedings.org"
ROW = re.compile(r'<a href="(p\d+)\.html">(.*?)</a>\s*<br>\s*<i>(.*?)</i>', re.S)
ABSTRACT = re.compile(r"<b>Abstract:</b>.*?<p[^>]*>(.*?)</p>", re.S)


def parse(page, series, year, number):
    from . import clean
    for pid, title, authors in ROW.findall(page):
        yield {
            "id": f"rss:{number}/{pid}", "source": "rss", "venue": series, "year": year,
            "title": clean(title), "authors": clean(authors),
            "url": f"{BASE}/{number}/{pid}.html", "pdf_url": f"{BASE}/{number}/{pid}.pdf",
        }


def parse_abstract(page):
    from . import clean
    m = ABSTRACT.search(page)
    return clean(m.group(1)) if m else None


def fetch(series, year, params, known=frozenset()):
    n = params["number"]
    for p in parse(get(f"{BASE}/{n}/index.html", delay=1).text, series, year, n):
        if params.get("abstracts", True) and p["id"] not in known:
            p["abstract"] = parse_abstract(get(p["url"], delay=1).text)
        yield p
