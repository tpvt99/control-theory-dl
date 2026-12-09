"""Citation watch: new papers that cite the anchor papers in watch.toml (via OpenAlex).

Records: database/records/citations.jsonl (git), one line per citing paper, with the anchors it cites and the
date we first saw it. The digest lists the ones first seen since the previous digest.
Cost: one list call per 100 citing papers ($0.0001 each); a daily run is a few calls."""
import datetime as dt
import json
import tomllib

from .db import ROOT
from .sources import openalex

WATCH = ROOT / "watch.toml"
RECORDS = ROOT / "database" / "records" / "citations.jsonl"
LOOKBACK_DAYS = 60   # OpenAlex indexes late; re-ask for this window every run and dedupe by id


def anchors():
    return tomllib.loads(WATCH.read_text()).get("anchor", []) if WATCH.exists() else []


def read():
    if not RECORDS.exists():
        return {}
    return {r["id"]: r for r in map(json.loads, RECORDS.read_text().splitlines()) if r}


def write(recs):
    RECORDS.parent.mkdir(parents=True, exist_ok=True)
    tmp = RECORDS.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(recs[k], ensure_ascii=False) + "\n" for k in sorted(recs)))
    tmp.replace(RECORDS)


def merge(recs, works, anchor_by_w, today, initial=False):
    """Pure: add citing `works` to `recs`. Returns the ids that are new. Keeps first_seen; unions `cites`.
    initial=True (first run): date first_seen by publication date, so the backlog does not look new."""
    new = []
    for w in works:
        p = openalex.work_to_paper(w)
        if not p:
            continue
        refs = {r.rsplit("/", 1)[-1] for r in w.get("referenced_works") or []}
        cited = sorted(anchor_by_w[a] for a in refs if a in anchor_by_w)
        old = recs.get(p["id"])
        ax = openalex.arxiv_id(w)
        p.update(cites=sorted(set(cited) | set(old["cites"] if old else [])),
                 first_seen=old["first_seen"] if old else (min(p["published"] or today, today) if initial else today),
                 arxiv=f"arxiv:{ax}" if ax else None, cited_by=w.get("cited_by_count"))
        recs[p["id"]] = p
        if not old:
            new.append(p["id"])
    return new


def run(full=False, today=None):
    """Fetch citing papers (all of them on the first run or with full=True). Returns (new records, all records)."""
    today = today or dt.date.today()
    anc = anchors()
    if not anc:
        return [], {}
    recs = read()
    anchor_by_w = {a["openalex"]: a["name"] for a in anc}
    since = None if (full or not recs) else (today - dt.timedelta(days=LOOKBACK_DAYS)).isoformat()
    works = []
    ids = list(anchor_by_w)
    for i in range(0, len(ids), 50):
        works += openalex.citing(ids[i:i + 50], since=since)
    new = merge(recs, works, anchor_by_w, today.isoformat(), initial=not recs)
    write(recs)
    return [recs[i] for i in new], recs


def since(cutoff_date):
    """Records first seen on or after `cutoff_date` (YYYY-MM-DD), newest anchors first."""
    return sorted((r for r in read().values() if r["first_seen"] >= cutoff_date),
                  key=lambda r: (r["published"] or ""), reverse=True)
