"""OpenAlex (api.openalex.org): metadata + abstracts for paywalled venues (ICRA, IROS, CDC, ACC, RA-L, TAC,
T-RO, Automatica). Data is CC0. params: source = "S4210217939" (an OpenAlex source id) and optional
abstracts = false for publishers that withhold them (Elsevier).

Key: OPENALEX_API_KEY in .env (optional; free account = $1/day budget, without one $0.10/day shared per IP
and no cursor paging). It is sent in an Authorization header, never in the URL, so it cannot leak into
logs or error messages. Costs (Nov 2026 docs): list+filter $0.0001/call, search $0.001/call, single work
free. Each response reports `meta.cost_usd`; `spent()` sums it for the run.

PDFs: IEEE/Elsevier copies are paywalled; when OpenAlex knows an arXiv copy, pdf_url points to it."""
import json
import re
import urllib.parse

from ..env import secret
from ..http import get

API = "https://api.openalex.org"
HAS_ABSTRACTS = True
MIN_PDF = 0.0          # only papers with an arXiv copy have a free PDF (25-60% per venue)
CHECK = dict(series="ICRA", year=2025, params={"source": "S4210217939"}, min_papers=1000)
SKIP_TYPES = {"paratext", "erratum", "editorial", "retraction", "letter", "peer-review"}
SELECT = "id,doi,title,authorships,abstract_inverted_index,publication_date,publication_year,ids,type,cited_by_count,primary_location"
_spent = [0.0]


def spent():
    """US dollars reported by OpenAlex for this process so far."""
    return round(_spent[0], 4)


def api_get(path, params, delay=0.2):
    """GET {API}/{path}?params with the key (if any) in a header. Returns the decoded JSON."""
    key = secret("OPENALEX_API_KEY")
    url = f"{API}/{path}?" + urllib.parse.urlencode(params, safe=":,|*")
    r = get(url, delay=delay, headers={"Authorization": f"Bearer {key}"} if key else None)
    d = r.json()
    _spent[0] += float((d.get("meta") or {}).get("cost_usd") or 0)
    return d


def has_key():
    return bool(secret("OPENALEX_API_KEY"))


def invert(index):
    """OpenAlex stores abstracts as {word: [positions]}; rebuild the text."""
    if not index:
        return None
    pos = {}
    for word, where in index.items():
        for i in where:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos)) or None


def arxiv_id(w):
    m = re.search(r"arxiv\.org/abs/([^\s?#]+?)(v\d+)?$", (w.get("ids") or {}).get("arxiv") or "")
    return m.group(1) if m else None


def work_to_paper(w, series=None, year=None):
    """One OpenAlex work -> paperhub record (None for front matter, errata, editorials)."""
    if w.get("type") in SKIP_TYPES or not w.get("title"):
        return None
    wid = w["id"].rsplit("/", 1)[-1]
    ax = arxiv_id(w)
    loc = w.get("primary_location") or {}
    src = loc.get("source") or {}
    return {
        "id": f"openalex:{wid}", "source": "openalex",
        "venue": series or src.get("display_name"), "year": year or w.get("publication_year"),
        "title": " ".join(w["title"].split()),
        "authors": ", ".join(a["author"]["display_name"] for a in w.get("authorships") or [] if a.get("author")),
        "abstract": invert(w.get("abstract_inverted_index")),
        "url": w.get("doi") or w["id"],
        "pdf_url": f"https://arxiv.org/pdf/{ax}" if ax else loc.get("pdf_url"),
        "published": w.get("publication_date"),
    }


def parse(page, series, year):
    """Pure: one /works response (JSON text or dict) -> paper dicts."""
    d = json.loads(page) if isinstance(page, str) else page
    for w in d.get("results", []):
        p = work_to_paper(w, series, year)
        if p:
            yield p


def fetch(series, year, params, known=frozenset()):
    flt = f"primary_location.source.id:{params['source']},publication_year:{year}"
    if has_key():   # cursor paging: no 10k cap
        cursor = "*"
        while cursor:
            d = api_get("works", {"filter": flt, "per_page": 100, "cursor": cursor, "select": SELECT})
            yield from parse(d, series, year)
            cursor = d["meta"].get("next_cursor") if d.get("results") else None
    else:            # basic paging: 100 per page, max 10,000 results (enough for one venue-year)
        for page in range(1, 101):
            d = api_get("works", {"filter": flt, "per_page": 100, "page": page, "select": SELECT})
            yield from parse(d, series, year)
            if page * 100 >= d["meta"]["count"]:
                break


# ------------------------------------------------------------------ search / citations / impact
def search(query, since=None, until=None, limit=25, sort=None):
    """Keyword search over all of OpenAlex ($0.001 per call). Returns (total, works)."""
    flt = ",".join(f for f in [f"from_publication_date:{since}" if since else None,
                               f"to_publication_date:{until}" if until else None] if f)
    params = {"search": query, "per_page": min(limit, 100), "select": SELECT}
    if flt:
        params["filter"] = flt
    if sort:
        params["sort"] = sort
    d = api_get("works", params)
    return d["meta"]["count"], d.get("results", [])


def citing(work_ids, since=None):
    """Works citing any of `work_ids` (OpenAlex W ids), newest first, all pages ($0.0001 per call)."""
    flt = "cites:" + "|".join(work_ids) + (f",from_publication_date:{since}" if since else "")
    out, page = [], 1
    while True:
        d = api_get("works", {"filter": flt, "per_page": 100, "page": page, "select": SELECT + ",referenced_works",
                              "sort": "publication_date:desc"})
        out += d.get("results", [])
        if page * 100 >= d["meta"]["count"] or not d.get("results") or page >= 20:
            return out
        page += 1


def lookup(ref):
    """One work by OpenAlex id (W...), DOI, or arXiv id (via its 10.48550 DOI). Single-work calls are free."""
    ref = ref.split(":", 1)[1] if ref.startswith(("arxiv:", "openalex:", "doi:")) else ref
    if re.fullmatch(r"W\d+", ref):
        path = f"works/{ref}"
    elif re.fullmatch(r"\d{4}\.\d{4,5}", ref):
        path = f"works/doi:10.48550/arXiv.{ref}"
    else:
        path = "works/doi:" + ref.replace("https://doi.org/", "")
    try:
        return api_get(path, {"select": SELECT})
    except Exception:
        return None
