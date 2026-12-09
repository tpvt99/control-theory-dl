"""Live health checks for every adapter + validation of each sync's output.

`paperhub check` runs each adapter's CHECK reference edition against the real site and verifies
count, required fields, unique ids, and that one sampled PDF link really returns a PDF.
A failure means the site changed its layout (or is down) and the adapter needs fixing."""
import datetime as dt
import json
import random

from .db import ROOT
from .http import get

HEALTH = ROOT / "database" / "health.json"


def validate(papers, min_papers, abstracts=False, min_pdf=0.9):
    """Problems with one fetch result (empty list = looks healthy)."""
    probs = []
    n = len(papers)
    if n < min_papers:
        probs.append(f"only {n} papers (expected >= {min_papers})")
    if n == 0:
        return probs
    ids = [p["id"] for p in papers]
    if len(set(ids)) != n:
        probs.append(f"{n - len(set(ids))} duplicate ids")
    needs = [("title", 1.0), ("authors", 0.95), ("pdf_url", min_pdf), ("url", 1.0)]
    if abstracts:   # adapters declaring HAS_ABSTRACTS must actually deliver them
        needs.append(("abstract", 0.9))
    for field, need in needs:
        frac = sum(bool(p.get(field)) for p in papers) / n
        if frac < need:
            probs.append(f"{field} present in only {frac:.0%}")
    return probs


def pdf_ok(url):
    try:
        r = get(url, delay=1, stream=True, tries=2)
        head = next(r.iter_content(8), b"")
        r.close()
        return head.startswith(b"%PDF")
    except Exception:
        return False


def run_all(kinds=None):
    from .sources import KINDS
    from .sources.arxiv import fetch_day
    targets = []
    if not kinds or "arxiv" in kinds:
        targets.append(("arxiv", lambda: list(fetch_day(["eess.SY"], "20261130")), 10, True, 0.9))
    for kind, mod in KINDS.items():
        if kinds and kind not in kinds:
            continue
        c = getattr(mod, "CHECK", None)
        if c is None:
            continue
        targets.append((kind, (lambda m=mod, c=c: list(m.fetch(c["series"], c["year"], c["params"]))),
                        c["min_papers"], getattr(mod, "HAS_ABSTRACTS", False), getattr(mod, "MIN_PDF", 0.9)))
    results = {}
    for kind, run, min_n, has_abs, min_pdf in targets:
        try:
            papers = run()
            probs = validate(papers, min_n, has_abs, min_pdf)
            sample = random.choice([p for p in papers if p.get("pdf_url")] or [None])
            if sample and not pdf_ok(sample["pdf_url"]):
                probs.append(f"PDF link did not return a PDF: {sample['pdf_url']}")
            results[kind] = {"ok": not probs, "papers": len(papers), "problems": probs}
        except Exception as e:
            results[kind] = {"ok": False, "papers": 0, "problems": [f"{type(e).__name__}: {e}"]}
        r = results[kind]
        print(f"  {'OK  ' if r['ok'] else 'FAIL'} {kind:10} {r['papers']:6} papers  {'; '.join(r['problems'])}")
    HEALTH.parent.mkdir(exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    merged = json.loads(HEALTH.read_text())["results"] if HEALTH.exists() else {}
    for r in results.values():
        r["checked_at"] = now
    merged.update(results)   # a partial check (`check jmlr`) keeps the other adapters' results
    HEALTH.write_text(json.dumps({"checked_at": now, "results": merged}, indent=1))
    return results
