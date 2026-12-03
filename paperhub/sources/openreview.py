"""OpenReview (ICLR, TMLR, NeurIPS before proceedings). Needs a free account:
set OPENREVIEW_USER / OPENREVIEW_PASS and `pip install openreview-py`. The anonymous REST API
is bot-challenged, so only the official client is used. params: venueid = "ICLR.cc/2026/Conference"."""
import os

CHECK = None   # needs credentials; checked only when they are set


def _load_dotenv():
    """Read KEY=VALUE lines from <repo>/.env (gitignored) into os.environ, without overriding."""
    from ..db import ROOT
    f = ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_client = None


def _get_client():
    """Log in once per process: OpenReview rate-limits logins (3 per window)."""
    global _client
    if _client is None:
        _load_dotenv()
        if not (os.environ.get("OPENREVIEW_USER") and os.environ.get("OPENREVIEW_PASS")):
            raise RuntimeError("OpenReview needs OPENREVIEW_USER / OPENREVIEW_PASS (free account)")
        import openreview  # uv add openreview-py
        _client = openreview.api.OpenReviewClient(
            baseurl="https://api2.openreview.net",
            username=os.environ["OPENREVIEW_USER"], password=os.environ["OPENREVIEW_PASS"])
    return _client


def fetch(series, year, params, known=frozenset()):
    client = _get_client()
    for n in client.get_all_notes(content={"venueid": params["venueid"]}):
        g = lambda k: (n.content.get(k) or {}).get("value")
        yield {
            "id": f"openreview:{n.id}", "source": "openreview", "venue": series, "year": year,
            "title": g("title"), "authors": ", ".join(g("authors") or []),
            "abstract": g("abstract"), "url": f"https://openreview.net/forum?id={n.id}",
            "pdf_url": f"https://openreview.net/pdf?id={n.id}",
        }
