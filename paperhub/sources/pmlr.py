"""PMLR proceedings (ICML, COLT, CoRL, L4DC, AISTATS, UAI). Static, fully open.

Each volume publishes `assets/bib/bibliography.bib` containing every paper WITH its abstract, so one
request per volume gives full metadata. The HTML index page (no abstracts) is only a fallback."""
import re

from ..http import get

CHECK = dict(series="L4DC", year=2025, params={"volume": "v283"}, min_papers=100)
HAS_ABSTRACTS = True
BASE = "https://proceedings.mlr.press"
PAPER = re.compile(r'<div class="paper">(.*?)</div>', re.S)
ENTRY = re.compile(r"^@InProceedings\{([^,]+),", re.M)
FIELD = re.compile(r"^\s*(\w+)\s*=\s*\{", re.M)


def _unlatex(s, braces):
    s = re.sub(r"\\([&%_#$])", r"\1", s) if not braces else re.sub(r"\\([&%_#])", r"\1", s)
    if not braces:                       # titles/authors: drop protective {braces}
        s = s.replace("{", "").replace("}", "")
    return " ".join(s.split())


def _fields(block):
    """BibTeX fields of one entry, with brace matching (abstracts contain $\\mathbb{R}^d$ etc.)."""
    out = {}
    for m in FIELD.finditer(block):
        depth, i = 1, m.end()
        while i < len(block) and depth:
            c = block[i]
            depth += (c == "{") - (c == "}")
            i += 1
        out.setdefault(m.group(1).lower(), block[m.end():i - 1])
    return out


def _authors(raw):
    names = []
    for a in re.split(r"\s+and\s+", " ".join(raw.split())):
        last, _, first = a.partition(",")
        names.append(f"{first.strip()} {last.strip()}".strip() if first else a.strip())
    return ", ".join(names)


def parse_bib(text, series, year, volume):
    parts = ENTRY.split(text)            # [pre, key, body, key, body, ...]
    for body in parts[2::2]:
        f = _fields(body)
        url = f.get("url", "").strip()
        if not url or not f.get("title"):
            continue
        slug = url.rsplit("/", 1)[-1].removesuffix(".html")
        yield {
            "id": f"pmlr:{volume}/{slug}", "source": "pmlr", "venue": series, "year": year,
            "title": _unlatex(f["title"], braces=False),
            "authors": _authors(_unlatex(f.get("author", ""), braces=False)) or None,
            "abstract": _unlatex(f["abstract"], braces=True) if f.get("abstract") else None,
            "url": url, "pdf_url": f.get("pdf", "").strip() or None,
        }


def parse(page, series, year, volume):
    """Fallback: HTML index (no abstracts)."""
    from . import clean
    for blk in PAPER.findall(page):
        t = re.search(r'class="title">(.*?)</p>', blk, re.S)
        a = re.search(r'class="authors">(.*?)</span>', blk, re.S)
        absu = re.search(r'href="([^"]+\.html)"', blk)
        pdf = re.search(r'href="([^"]+\.pdf)"', blk)
        if not (t and absu):
            continue
        url = absu.group(1)
        slug = url.rsplit("/", 1)[-1].removesuffix(".html")
        yield {
            "id": f"pmlr:{volume}/{slug}", "source": "pmlr", "venue": series, "year": year,
            "title": clean(t.group(1)),
            "authors": clean(a.group(1).replace("&nbsp;", " ")) if a else None,
            "url": url, "pdf_url": pdf.group(1) if pdf else None,
        }


def fetch(series, year, params, known=frozenset()):
    v = params["volume"]
    try:
        papers = list(parse_bib(get(f"{BASE}/{v}/assets/bib/bibliography.bib", delay=1, timeout=180).text,
                                series, year, v))
    except Exception:
        papers = []
    if not papers:   # bib missing/empty (e.g. brand-new volume): fall back to the HTML index
        papers = list(parse(get(f"{BASE}/{v}/", delay=1).text, series, year, v))
    yield from papers
