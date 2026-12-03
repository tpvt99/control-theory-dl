"""NeurIPS via papers.nips.cc, and ICLR via proceedings.iclr.cc (same site software; static, open,
no login, no abstracts). Edition params: base = "https://proceedings.iclr.cc", source = "iclr".
Proceedings appear months after the conference; until then the main track is on OpenReview.
`categories` holds the track: Conference | Datasets_and_Benchmarks_Track | Creative_AI_Track ..."""
import re

from ..http import get

CHECK = dict(series="NeurIPS", year=2024, params={}, min_papers=4000)
ITEM = re.compile(r'<a title="paper title" href="(/paper_files/paper/\d+/hash/[^"]+)">(.*?)</a>'
                  r'\s*<span class="paper-authors">(.*?)</span>', re.S)
BASE = "https://papers.nips.cc"


def parse(page, series, year, base=BASE, source="nips"):
    from . import clean
    for href, title, authors in ITEM.findall(page):
        name = href.rsplit("/", 1)[-1]                      # <hash>-Abstract-<Track>.html
        h, _, rest = name.partition("-Abstract")
        track = rest.lstrip("-").removesuffix(".html") or "Conference"
        pdf = href.replace("/hash/", "/file/").replace("-Abstract", "-Paper").removesuffix(".html") + ".pdf"
        yield {
            "id": f"{source}:{year}/{h}", "source": source, "venue": series, "year": year,
            "title": clean(title), "authors": clean(authors), "categories": track,
            "url": base + href, "pdf_url": base + pdf,
        }


def fetch(series, year, params, known=frozenset()):
    base = params.get("base", BASE)
    yield from parse(get(f"{base}/paper_files/paper/{year}", delay=1, timeout=300).text, series, year,
                     base, params.get("source", "nips"))


def parse_abstract(page):
    """Per-paper page: <p class="paper-abstract"><p>…</p></p></section>"""
    from . import clean
    m = re.search(r'class="paper-abstract">(.*?)</section>', page, re.S)
    return clean(m.group(1)) if m else None
