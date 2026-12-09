"""venues.toml helpers: editions, due-for-sync logic, coverage report."""
import datetime as dt
import tomllib

from . import store
from .db import ROOT

PERIOD = {"daily": 1, "weekly": 7, "monthly": 30}
RETRY_DAYS = 7   # unpublished / incomplete editions are retried weekly


def load():
    return tomllib.loads((ROOT / "venues.toml").read_text())


def record_name(series, year):
    return f"{series.lower()}{year}"


def editions(cfg):
    from .sources import KINDS
    for series, v in cfg.items():
        for y, params in v.get("editions", {}).items():
            kind = params.get("kind", v.get("kind"))   # an edition may override the adapter
            if kind in KINDS:
                yield series, int(y), {**v, "kind": kind}, params


def last_sync(con, name):
    r = con.execute("SELECT day, seen FROM fetch_log WHERE source=? ORDER BY day DESC LIMIT 1",
                    (f"venue:{name}",)).fetchone()
    return (dt.date.fromisoformat(r["day"]), r["seen"]) if r else (None, None)


def due(con, series, year, v, today):
    """(is_due, reason)."""
    name = record_name(series, year)
    have = len(store.read(store.venue_path(name)))
    last, _ = last_sync(con, name)
    age = (today - last).days if last else None
    period = PERIOD.get(v.get("frequency"))
    if have == 0:
        return (age is None or age >= RETRY_DAYS), "never fetched / not yet published"
    if period and year >= today.year - 1:
        return (age is None or age >= period), f"{v['frequency']} source"
    if have < v.get("min_papers", 0):
        return (age is None or age >= RETRY_DAYS), f"incomplete ({have} < {v['min_papers']})"
    return False, "complete"


def expected_latest(v, today):
    """Latest edition year that should be out by now, from `release` (month; 13 = Jan next year)."""
    rel = v.get("release")
    if not rel or v.get("frequency") not in ("yearly", "biennial"):
        return None
    for y in range(today.year, today.year - 3, -1):
        m = rel - 1
        if dt.date(y + m // 12, m % 12 + 1, 1) <= today:
            if v["frequency"] == "biennial":
                yrs = [int(k) for k in v.get("editions", {})]
                if yrs and (y - yrs[0]) % 2:
                    continue
            return y
    return None


def report(con, today):
    cfg = load()
    from .sources import KINDS
    rows = []
    for series, v in cfg.items():
        kind = v.get("kind")
        if kind == "arxiv":
            r = con.execute("SELECT MAX(day) FROM fetch_log WHERE source='arxiv' AND seen > 0").fetchone()[0]
            rows.append((series, v["field"], kind, v["frequency"], f"last day fetched {r}", "OK" if r else "NOT SYNCED"))
            continue
        if kind not in KINDS:
            rows.append((series, v.get("field", ""), "-", v.get("frequency", ""), "", "NO ADAPTER: " + v.get("desc", "")))
            continue
        eds, flags = [], []
        for y, _ in sorted(v.get("editions", {}).items()):
            n = len(store.read(store.venue_path(record_name(series, y))))
            eds.append(f"{y}:{n if n else '-'}")
            if n == 0:
                flags.append(f"NOT SYNCED {y}")
            elif n < v.get("min_papers", 0):
                flags.append(f"LOW {y} ({n}<{v['min_papers']})")
            if n and v.get("abstracts", True):   # abstracts = false: the publisher withholds them, nothing to crawl
                tot, have = con.execute("SELECT COUNT(*), COUNT(abstract) FROM papers WHERE venue=? AND year=?",
                                        (series, int(y))).fetchone()
                if tot and have / tot < 0.9:
                    flags.append(f"ABSTRACTS {y}: {have / tot:.0%} (run `paperhub abstracts --venue {series}`)")
        exp = expected_latest(v, today)
        if exp and str(exp) not in v.get("editions", {}):
            flags.append(f"MISSING {exp}? (add edition to venues.toml)")
        rows.append((series, v["field"], kind, v["frequency"], " ".join(eds), "; ".join(flags) or "OK"))
    return rows
