"""Reading queue: the best unread papers, and their full text.

A paper counts as read once it has a note under research/deepreads/. Downloading and converting is mechanical
and unattended (`fetch_per_day` in interests.toml [reading]).
"""
import datetime as dt
import hashlib
import json
import subprocess
import tomllib

from . import digest
from .db import ROOT

DEFAULTS = {"fetch_per_day": 150}


def config():
    cfg = tomllib.loads((ROOT / "interests.toml").read_text()).get("reading", {})
    return {**DEFAULTS, **cfg}


def _rel(r, top):
    safe = r["id"].split(":", 1)[1].replace("/", "_")
    return ROOT / top / r["source"] / str(r["venue"] or "x").replace("/", "_") / str(r["year"]) / safe


def text_path(r):
    base = _rel(r, "raw-data/fulltext")
    return base.with_name(base.name + ".txt")   # not with_suffix: ids contain dots


def deep_path(r):
    base = _rel(r, "research/deepreads")
    return base.with_name(base.name + ".md")


def convert(pdf, out):
    """PDF -> plain text with pdftotext (reading order, no layout columns). Returns word count."""
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdftotext", str(pdf), str(out)], check=True, capture_output=True, timeout=120)
    text = out.read_text(errors="replace")
    return len(text.split())


CACHE = ROOT / "database" / "score_cache.json"


def _scores(rows):
    """Interest scores with an on-disk cache (scoring tens of thousands of abstracts takes ~100 s).
    An entry is reused only if the interests file and the abstract length are unchanged."""
    topics, bonus = digest.load_interests()
    sig = hashlib.md5((ROOT / "interests.toml").read_bytes()).hexdigest()
    cache = {}
    if CACHE.exists():
        try:
            c = json.loads(CACHE.read_text())
            cache = c["scores"] if c.get("sig") == sig else {}
        except (ValueError, KeyError):
            pass
    out, dirty = [], False
    for r in rows:
        n = len(r["abstract"] or "")
        hit = cache.get(r["id"])
        if not hit or hit[0] != n:
            s, h = digest.score(r, topics, bonus)
            hit = cache[r["id"]] = [n, s, h]
            dirty = True
        out.append((r, hit[1], hit[2]))
    if dirty:
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps({"sig": sig, "scores": cache}))
    return out


def candidates(con, n, venue=None, year=None, since=None, min_score=0.1, min_year=None):
    """Best unread papers by interests score (needs an abstract; skips papers that already have a note)."""
    q, args = "SELECT * FROM papers WHERE abstract IS NOT NULL", []
    if venue:
        q += " AND LOWER(venue)=LOWER(?)"
        args.append(venue)
    if year:
        q += " AND year=?"
        args.append(year)
    if since:
        q += " AND COALESCE(published, '') >= ?"
        args.append(since)
    if not (year or since):   # default: last two years, which is what you would read anyway (and keeps scoring fast)
        q += " AND year >= ?"
        args.append(min_year or dt.date.today().year - 1)
    scored = []
    for r, s, hit in _scores(con.execute(q, args).fetchall()):
        if s >= min_score and not deep_path(r).exists():
            scored.append((s, r["published"] or "", r, hit))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return scored[:n]
