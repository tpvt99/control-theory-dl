"""arXiv via the public API (no key exists). arXiv's rule: >=3s between requests, one connection.

Cross-listing: `cat:X` matches papers whose primary OR cross-listed category is X.
We dedupe by arXiv id; `categories` stores the primary first, then cross-lists."""
import re
import xml.etree.ElementTree as ET
from ..http import get

NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom",
      "os": "http://a9.com/-/spec/opensearch/1.1/"}
API = "https://export.arxiv.org/api/query"


def fetch_day(categories, day, page=500):
    """Yield papers first submitted on `day` (YYYYMMDD, UTC) in any of `categories`."""
    cat_q = "(" + "+OR+".join(f"cat:{c}" for c in categories) + ")"
    q = f"{cat_q}+AND+submittedDate:[{day}0000+TO+{day}2359]"
    start, total = 0, None
    while total is None or start < total:
        url = (f"{API}?search_query={q}&start={start}&max_results={page}"
               f"&sortBy=submittedDate&sortOrder=ascending")
        root = ET.fromstring(get(url, delay=3.1).content)
        total = int(root.find("os:totalResults", NS).text)
        entries = root.findall("a:entry", NS)
        if not entries:  # API occasionally returns an empty page mid-result; stop rather than loop
            break
        for e in entries:
            yield _parse(e)
        start += len(entries)


def _parse(e):
    aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[1]
    base = re.sub(r"v\d+$", "", aid)
    prim = e.find("arxiv:primary_category", NS)
    primary = prim.get("term") if prim is not None else None
    cats = [c.get("term") for c in e.findall("a:category", NS)]
    if primary:
        cats = [primary] + [c for c in cats if c != primary]
    pub = e.find("a:published", NS).text
    return {
        "id": f"arxiv:{base}", "source": "arxiv", "venue": "arXiv", "year": int(pub[:4]),
        "title": " ".join(e.find("a:title", NS).text.split()),
        "authors": ", ".join(a.find("a:name", NS).text for a in e.findall("a:author", NS)),
        "abstract": " ".join(e.find("a:summary", NS).text.split()),
        "url": f"https://arxiv.org/abs/{base}", "pdf_url": f"https://arxiv.org/pdf/{base}",
        "categories": " ".join(cats), "published": pub,
    }
