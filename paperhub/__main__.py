import argparse
import datetime as dt
import sys
from pathlib import Path

from . import db, store, venues
from .http import get

ROOT = db.ROOT


def _ingest(papers, con):
    new = sum(db.upsert(con, p) for p in papers)
    con.commit()
    return new


def pdf_rel(r):
    """Where a paper's PDF lives locally (relative to repo root). Deterministic from the id."""
    safe = r["id"].split(":", 1)[1].replace("/", "_")
    return Path("raw-data") / "pdfs" / r["source"] / str(r["venue"] or "x").replace("/", "_") / str(r["year"]) / f"{safe}.pdf"


# ------------------------------------------------------------------ venues
def cmd_sync(a):
    """sync [SERIES | SERIES:YEAR ...] [--due]"""
    from .checks import validate
    from .sources import KINDS
    cfg = venues.load()
    con = db.connect()
    today = dt.date.today()
    targets = []
    for series, year, v, params in venues.editions(cfg):
        if a.names and series not in a.names and f"{series}:{year}" not in a.names:
            continue
        if a.due:
            is_due, why = venues.due(con, series, year, v, today)
            if not is_due:
                continue
            print(f"[{series} {year}] due: {why}")
        targets.append((series, year, v, params))
    if a.names:
        known_series = {s for s, *_ in venues.editions(cfg)}
        for n in a.names:
            if n.split(":")[0] not in known_series:
                print(f"unknown venue/edition {n!r} (see `paperhub venues`)")
    if not targets:
        print("nothing to sync")
    bad = 0
    for series, year, v, params in targets:
        name = venues.record_name(series, year)
        known = {r[0] for r in con.execute(
            "SELECT id FROM papers WHERE venue=? AND year=? AND abstract IS NOT NULL", (series, year))}
        print(f"[{series} {year}] {v['kind']} ...", flush=True)
        try:
            papers = list(KINDS[v["kind"]].fetch(series, year, params, known))
        except Exception as e:   # not published yet, site down, login missing, layout changed
            print(f"  FAILED: {type(e).__name__}: {e}")
            con.execute("INSERT OR REPLACE INTO fetch_log (source, day, seen, new) VALUES (?, ?, -1, 0)",
                        (f"venue:{name}", today.isoformat()))
            con.commit()
            bad += 1
            continue
        mod = KINDS[v["kind"]]
        probs = validate(papers, v.get("min_papers", 1),
                         getattr(mod, "HAS_ABSTRACTS", False) and params.get("abstracts", v.get("abstracts", True)),
                         getattr(mod, "MIN_PDF", 0.9))
        new = _ingest(papers, con)
        lines = store.merge_write(store.venue_path(name), papers) if papers else 0
        con.execute("INSERT OR REPLACE INTO fetch_log (source, day, seen, new) VALUES (?, ?, ?, ?)",
                    (f"venue:{name}", today.isoformat(), len(papers), new))
        con.commit()
        print(f"  {len(papers)} seen, {new} new, database/records/venues/{name}.jsonl has {lines}"
              + (f"  !! {'; '.join(probs)}" if probs else ""))
    if bad:
        print(f"{bad} edition(s) failed")
    if any(v["kind"] == "openalex" for _, _, v, _ in targets):
        from .sources import openalex
        print(f"OpenAlex cost this run: ${openalex.spent():.4f}" + ("" if openalex.has_key() else " (no API key: shared $0.10/day)"))


def cmd_venues(a):
    con = db.connect()
    rows = venues.report(con, dt.date.today())
    w = [max(len(str(r[i])) for r in rows) for i in range(5)]
    for r in rows:
        print("  ".join(str(r[i]).ljust(w[i]) for i in range(5)) + "  " + r[5])


def cmd_check(a):
    from .checks import run_all
    print("Live adapter checks (fetch a reference edition, validate fields, sample a PDF):")
    res = run_all(a.kinds or None)
    if not all(r["ok"] for r in res.values()):
        sys.exit(1)


# ------------------------------------------------------------------ arXiv
OVERLAP_DAYS = 3   # re-check recent days: papers reach the API ~1 business day after submission
FIRST_RUN_DAYS = 3
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def parse_day(s, today):
    """YYYY-MM-DD | YYYYMMDD | today | yesterday | monday..sunday (most recent, incl. today) | Nd (N days ago)"""
    s = s.strip().lower()
    if s == "today":
        return today
    if s == "yesterday":
        return today - dt.timedelta(days=1)
    if s in WEEKDAYS:
        return today - dt.timedelta(days=(today.weekday() - WEEKDAYS.index(s)) % 7)
    if s.lstrip("-").endswith("d") and s.lstrip("-")[:-1].isdigit():   # 5d or -5d = 5 days ago
        return today - dt.timedelta(days=int(s.lstrip("-")[:-1]))
    return dt.datetime.strptime(s.replace("-", ""), "%Y%m%d").date()


def arxiv_plan(con, a, today):
    """Return (first_day, last_day, description)."""
    if a.day:
        d = parse_day(a.day, today)
        return d, d, "single day"
    if a.frm:
        return parse_day(a.frm, today), parse_day(a.to, today) if a.to else today, "range"
    # Only days that returned papers count: the API lags, so an empty recent day is retried next run
    # instead of moving the catch-up window past it.
    last = con.execute("SELECT MAX(day) FROM fetch_log WHERE source='arxiv' AND seen > 0").fetchone()[0]
    if last is None:
        return today - dt.timedelta(days=FIRST_RUN_DAYS), today, "first run"
    last_d = min(dt.date.fromisoformat(last), today)
    return last_d - dt.timedelta(days=OVERLAP_DAYS), today, f"catch-up (last fetched day {last})"


def cmd_arxiv(a):
    from .sources.arxiv import fetch_day
    cats = a.cats.split(",") if a.cats else venues.load()["arxiv"]["categories"]
    con = db.connect()
    today = dt.date.today()
    if a.status:
        for r in con.execute("SELECT day, seen, new, ran_at FROM fetch_log WHERE source='arxiv' "
                             "ORDER BY day DESC LIMIT 14"):
            print(f"{r['day']}  seen={r['seen']:5}  new={r['new']:5}  fetched {r['ran_at']} UTC")
        return
    d0, d1, mode = arxiv_plan(con, a, today)
    days = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    print(f"[arxiv] {mode}: {d0} .. {d1} ({len(days)} days), categories: {' '.join(cats)}")
    if a.dry_run:
        return
    tot_new = 0
    for d in days:
        papers = list(fetch_day(cats, d.strftime("%Y%m%d")))
        seen, new = len(papers), _ingest(papers, con)
        store.merge_write(store.arxiv_day_path(d), papers)
        # keep `new` cumulative so re-checking a day doesn't erase how many papers it added
        con.execute("INSERT INTO fetch_log (source, day, seen, new) VALUES ('arxiv', ?, ?, ?) "
                    "ON CONFLICT(source, day) DO UPDATE SET seen=excluded.seen, new=new+excluded.new, "
                    "ran_at=CURRENT_TIMESTAMP", (d.isoformat(), seen, new))
        con.commit()
        tot_new += new
        print(f"  {d} {d.strftime('%a')}: {seen:5} papers, {new:5} new")
    print(f"done: {tot_new} new papers")


# ------------------------------------------------------------------ abstracts
def parse_budget(s):
    s = s.strip().lower()
    return float(s[:-1]) * {"s": 1, "m": 60, "h": 3600}[s[-1]] if s[-1] in "smh" else float(s) * 60


def cmd_abstracts(a):
    from . import abstracts
    con = db.connect()
    if a.status:
        for r in con.execute("SELECT source, venue, year, COUNT(*) n, COUNT(abstract) a FROM papers "
                             "WHERE source != 'arxiv' GROUP BY 1,2,3 HAVING a < n ORDER BY 3 DESC, 2"):
            print(f"{r['venue']:9} {r['year']}  {r['a']:6}/{r['n']:<6} have abstracts")
        return
    abstracts.run(con, venue=a.venue, budget_s=parse_budget(a.budget), limit=a.limit, delay=a.delay)


# ------------------------------------------------------------------ digest
def cmd_digest(a):
    from .digest import build
    out, n_arx, n_ven = build(db.connect(), top=a.top, since=a.since)
    print(f"{out.relative_to(ROOT)}: {n_arx} arXiv + {n_ven} venue papers")


# ------------------------------------------------------------------ PDFs & reading
def _forget_deleted(con):
    """PDFs are temporary: drop the stored path of any file that has been deleted, so it can be fetched again."""
    gone = [(r["id"],) for r in con.execute("SELECT id, pdf_path FROM papers WHERE pdf_path IS NOT NULL")
            if not (ROOT / r["pdf_path"]).exists()]
    con.executemany("UPDATE papers SET pdf_path=NULL WHERE id=?", gone)
    con.commit()


def cmd_download(a):
    con = db.connect()
    _forget_deleted(con)
    if a.ids:
        rows = con.execute(f"SELECT * FROM papers WHERE pdf_path IS NULL AND id IN ({','.join('?'*len(a.ids))})",
                           a.ids).fetchall()
    else:
        q = "SELECT * FROM papers WHERE pdf_url IS NOT NULL AND pdf_path IS NULL"
        args = []
        for col in ("source", "venue", "year"):
            if getattr(a, col):
                q += f" AND {col}=?"
                args.append(getattr(a, col))
        q += " ORDER BY published DESC, year DESC"
        if a.limit:
            q += f" LIMIT {int(a.limit)}"
        rows = con.execute(q, args).fetchall()
    _download_rows(con, rows)


def _download_rows(con, rows):
    print(f"{len(rows)} PDFs to fetch")
    for i, r in enumerate(rows, 1):
        rel = pdf_rel(r)
        out = ROOT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            if r["source"] == "openreview":   # anonymous PDF requests get 403; use the logged-in client
                from .sources import openreview
                import time
                time.sleep(1.0)
                data = openreview._get_client().get_pdf(r["id"].split(":", 1)[1])
            else:
                data = get(r["pdf_url"], delay=3.1 if r["source"] == "arxiv" else 1.0).content
            if not data.startswith(b"%PDF"):
                raise ValueError("not a PDF")
            out.write_bytes(data)
            con.execute("UPDATE papers SET pdf_path=? WHERE id=?", (str(rel), r["id"]))
            con.commit()
            print(f"[{i}/{len(rows)}] ok {r['id']} -> {rel}")
        except Exception as e:
            print(f"[{i}/{len(rows)}] FAIL {r['id']}: {e}")


def cmd_queue(a):
    from . import reading
    con = db.connect()
    cfg = reading.config()
    n = a.show or 20
    since = a.since or ((dt.date.today() - dt.timedelta(days=a.days)).isoformat() if a.days else None)
    top = reading.candidates(con, n, a.venue, a.year, since)
    ready = 0
    for s, _, r, hit in top:
        has = reading.text_path(r).exists()
        ready += has
        print(f"{'T' if has else '.'} {s:5.1f}  {r['id']:<28} {r['venue']} {r['year']}  {r['title'][:70]}")
    print(f"{ready}/{len(top)} have full text (T). Missing ones: `fulltext` fetches them "
          f"(<= {cfg['fetch_per_day']}/day).")


def cmd_fulltext(a):
    """Download PDFs and convert to text for the top of the queue (or given ids)."""
    from . import reading
    con = db.connect()
    cfg = reading.config()
    if a.ids:
        rows = [find_paper(con, i) for i in a.ids]
    else:
        n = a.limit or cfg["fetch_per_day"]
        since = (dt.date.today() - dt.timedelta(days=a.days)).isoformat() if a.days else None
        rows = [r for _, _, r, _ in reading.candidates(con, n * 3, a.venue, a.year, since)
                if not reading.text_path(r).exists()][:n]
    print(f"{len(rows)} papers to fetch + convert")
    ok = 0
    for i, r in enumerate(rows, 1):
        try:
            pdf = ROOT / pdf_rel(r)
            if not pdf.exists():
                _download_rows(con, [r])
            if not pdf.exists():
                continue
            words = reading.convert(pdf, reading.text_path(r))
            if words < 1500:
                print(f"  warn {r['id']}: only {words} words (scan or failed extraction)")
            ok += 1
        except Exception as e:
            print(f"[{i}/{len(rows)}] FAIL {r['id']}: {e}")
    print(f"{ok}/{len(rows)} converted -> raw-data/fulltext/")


def cmd_trend(a):
    from . import search as srch, trend
    con = db.connect()
    idx, _ = srch.open_index(con)
    areas = {k: v for k, v in trend.load_areas().items() if not a.area or k in a.area}
    series = {x.lower() for x in (a.series or ["ICLR", "NeurIPS", "ICML", "CVPR", "CoRL", "ACL", "EMNLP"])}
    ok, skipped = trend.usable_editions(con)
    cols = sorted(e for e in ok if e[0].lower() in series and a.from_year <= e[1] <= a.to_year)
    print("share of each edition's papers matching the area (%); editions with <90% abstracts are left out")
    print(f"{'area':<18}" + "".join(f"{v[:7] + ' ' + str(y)[2:]:>11}" for v, y in cols))
    for name, terms in areas.items():
        c = trend.area_counts(idx, terms)
        print(f"{name:<18}" + "".join(f"{100.0 * c.get(e, 0) / ok[e]:>10.1f}%" for e in cols))
    print("papers per edition: " + ", ".join(f"{v} {y}={ok[(v, y)]}" for v, y in cols))
    left = sorted(f"{v} {y}" for v, y in skipped if v.lower() in series and a.from_year <= y <= a.to_year)
    if left:
        print("left out (abstracts incomplete or edition too small): " + ", ".join(left))


def find_paper(con, ident):
    """Exact id, or a bare id like 2611.37732 / a unique suffix."""
    r = con.execute("SELECT * FROM papers WHERE id=?", (ident,)).fetchone()
    if r:
        return r
    rows = con.execute("SELECT * FROM papers WHERE id LIKE ?", (f"%{ident}",)).fetchall()
    if len(rows) == 1:
        return rows[0]
    sys.exit(f"{'no paper' if not rows else str(len(rows)) + ' papers'} match {ident!r}"
             + ("".join(f"\n  {x['id']}  {x['title'][:70]}" for x in rows[:8])))


def cmd_paper(a):
    """Everything about one paper: metadata, abstract, where its PDF and deep-read note live."""
    from . import reading
    con = db.connect()
    _forget_deleted(con)
    r = find_paper(con, a.id)
    if a.download and not r["pdf_path"] and r["pdf_url"]:
        _download_rows(con, [r])
        r = find_paper(con, r["id"])
    pdf = (ROOT / r["pdf_path"]) if r["pdf_path"] else None
    st = lambda p: "exists" if p and p.exists() else "missing"
    print(f"id:        {r['id']}\ntitle:     {r['title']}\nauthors:   {r['authors']}\n"
          f"venue:     {r['venue']} {r['year']}   categories: {r['categories']}\nurl:       {r['url']}\n"
          f"pdf:       {pdf if pdf else '(not downloaded)'}  [{st(pdf)}]   remote: {r['pdf_url']}\n"
          f"deep-read: {reading.deep_path(r)}  [{st(reading.deep_path(r))}]\n\nabstract: {r['abstract'] or '(none yet)'}")


def cmd_search(a):
    from . import search
    con = db.connect()
    idx, rebuilt = search.open_index(con)
    if rebuilt:
        print("(search index rebuilt)", file=sys.stderr)
    year = int(a.year) if a.year else None
    total, counts, rows = search.search(idx, " ".join(a.query), venue=a.venue, year=year, source=a.source,
                                        limit=a.limit, any_word=a.any, author=a.author)
    what = " ".join(a.query) + (f" [author: {a.author}]" if a.author else "")
    if not total:
        print(f"no papers match: {what}")
        return
    print(f"{total} papers match: {what}")
    print("by edition: " + ", ".join(f"{c['venue']} {c['year']} ({c['n']})" for c in counts[:12])
          + (" …" if len(counts) > 12 else ""))
    print(f"top {len(rows)} by relevance (title matches rank above abstract matches):\n")
    for i, r in enumerate(rows, 1):
        names = [x.strip() for x in (r["authors"] or "").split(",")]
        au = ", ".join(names[:3]) + (" et al." if len(names) > 3 else "")
        print(f"{i:2}. [{r['venue']} {r['year']}] {r['title']}\n    {au}  ·  {r['id']}")
        if r["snip"]:
            print(f"    {r['snip']}")


# ------------------------------------------------------------------ data management
def cmd_rebuild(a):
    """Recreate papers.db from database/records/*.jsonl (e.g. on a new machine after git pull)."""
    if a.fresh and db.DB_PATH.exists():
        db.DB_PATH.unlink()
    con = db.connect()
    files = store.all_files()
    total = new = 0
    for f in files:
        papers = store.read(f)
        for p in papers:   # old papers must not look "new" to the digest
            p["added_at"] = (p.get("published") or f"{p.get('year') or 1970}-01-01")[:19].replace("T", " ")
        total += len(papers)
        new += _ingest(papers, con)
        if f.parent.parent.name == "arxiv":   # database/records/arxiv/<year>/<day>.jsonl -> fetch_log
            con.execute("INSERT INTO fetch_log (source, day, seen, new) VALUES ('arxiv', ?, ?, ?) "
                        "ON CONFLICT(source, day) DO UPDATE SET seen=MAX(seen, excluded.seen)",
                        (f.stem, len(papers), len(papers)))
    linked = 0
    for r in con.execute("SELECT * FROM papers WHERE pdf_path IS NULL").fetchall():
        if (ROOT / pdf_rel(r)).exists():
            con.execute("UPDATE papers SET pdf_path=? WHERE id=?", (str(pdf_rel(r)), r["id"]))
            linked += 1
    con.commit()
    print(f"{len(files)} record files, {total} papers, {new} new in DB, {linked} local PDFs linked")


def cmd_stats(a):
    con = db.connect()
    for r in con.execute("SELECT source, venue, year, COUNT(*) n, COUNT(abstract) abs, COUNT(pdf_path) pdfs "
                         "FROM papers GROUP BY 1,2,3 ORDER BY 3 DESC,2"):
        print(f"{r['source']:10} {str(r['venue']):9} {r['year']}  papers={r['n']:6} abstracts={r['abs']:6} pdfs={r['pdfs']:5}")


# ------------------------------------------------------------------ OpenAlex: citation watch, web search, impact
def _oa_line(w):
    from .sources.openalex import arxiv_id
    loc = (w.get("primary_location") or {}).get("source") or {}
    ax = arxiv_id(w)
    venue = (loc.get("display_name") or "-")[:40]
    ref = f"arxiv:{ax}" if ax else (w.get("doi") or w["id"]).replace("https://doi.org/", "doi:")
    return f"[{w.get('publication_year')}] {w.get('title')}  ·  {venue}  ·  cited {w.get('cited_by_count')}  ·  {ref}"


def cmd_cites(a):
    from . import cites
    from .sources import openalex
    new, recs = cites.run(full=a.full)
    print(f"[cites] {len(cites.anchors())} anchors, {len(recs)} citing papers known, {len(new)} new"
          f"  (OpenAlex cost ${openalex.spent():.4f})")
    for r in (new if not a.all else sorted(recs.values(), key=lambda r: r["published"] or "", reverse=True)):
        print(f"  [{r['published']}] {r['title']}\n      cites: {'; '.join(r['cites'])}"
              f"  ·  {r.get('arxiv') or r['url']}")


def cmd_oasearch(a):
    from .sources import openalex
    since = f"{a.since}-01-01" if a.since and len(a.since) == 4 else a.since
    total, works = openalex.search(" ".join(a.query), since=since, limit=a.limit,
                                   sort="cited_by_count:desc" if a.cited else None)
    print(f"{total} works in OpenAlex match: {' '.join(a.query)}" + (f" (since {since})" if since else "")
          + f"  ·  top {len(works)} by {'citations' if a.cited else 'relevance'}  ·  cost ${openalex.spent():.4f}")
    for i, w in enumerate(works, 1):
        print(f"{i:3}. {_oa_line(w)}")


def cmd_impact(a):
    from .sources import openalex
    for ref in a.ids:
        w = openalex.lookup(ref)
        print(f"{ref}: " + (_oa_line(w) + f"  ·  {w['id'].rsplit('/', 1)[-1]}" if w else "not found in OpenAlex"))


def main():
    ap = argparse.ArgumentParser(prog="paperhub")
    sp = ap.add_subparsers(required=True)

    s = sp.add_parser("arxiv", help="fetch arXiv metadata; no args = catch up since last fetch")
    s.add_argument("--day", help="one day: 2026-11-30 | today | yesterday | monday | 3d")
    s.add_argument("--from", dest="frm", help="range start (same formats as --day)")
    s.add_argument("--to", help="range end, default today")
    s.add_argument("--cats", help="comma list, overrides venues.toml")
    s.add_argument("--status", action="store_true", help="show recently fetched days")
    s.add_argument("--dry-run", action="store_true", help="show which days would be fetched")
    s.set_defaults(f=cmd_arxiv)

    s = sp.add_parser("sync", help="fetch venue editions from venues.toml")
    s.add_argument("names", nargs="*", help="series (ICML) or edition (ICML:2025); default all")
    s.add_argument("--due", action="store_true", help="only editions that are due (new/incomplete/periodic)")
    s.set_defaults(f=cmd_sync)

    s = sp.add_parser("venues", help="coverage report: what is synced, low, missing, unsupported")
    s.set_defaults(f=cmd_venues)

    s = sp.add_parser("check", help="live health check of every adapter")
    s.add_argument("kinds", nargs="*", help="only these adapters (pmlr, cvf, acl, ...)")
    s.set_defaults(f=cmd_check)

    s = sp.add_parser("abstracts", help="fetch missing abstracts from per-paper pages (CVF, ECCV, NeurIPS)")
    s.add_argument("--venue", help="e.g. CVPR, ECCV, NeurIPS")
    s.add_argument("--budget", default="30m", help="max run time, e.g. 20m, 2h (default 30m)")
    s.add_argument("--limit", type=int)
    s.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1.0)")
    s.add_argument("--status", action="store_true", help="list venues still lacking abstracts")
    s.set_defaults(f=cmd_abstracts)

    s = sp.add_parser("search", help="full-text search of titles/abstracts/authors, e.g. search segmentation --venue ICML --year 2026")
    s.add_argument("query", nargs="*", help='words (AND-ed, stemmed); "quote phrases"')
    s.add_argument("--venue", help="e.g. ICML, CVPR, arXiv"); s.add_argument("--year")
    s.add_argument("--source", help="pmlr, acl, cvf, arxiv, ..."); s.add_argument("--author", help="author name words")
    s.add_argument("--any", action="store_true", help="match ANY word instead of all")
    s.add_argument("--limit", type=int, default=15)
    s.set_defaults(f=cmd_search)

    s = sp.add_parser("paper", help="show one paper: metadata, abstract, paths (add --download for the PDF)")
    s.add_argument("id", help="e.g. arxiv:2611.37732 or just 2611.37732")
    s.add_argument("--download", action="store_true")
    s.set_defaults(f=cmd_paper)

    s = sp.add_parser("queue", help="the best unread papers (T = full text ready)")
    s.add_argument("--show", type=int, help="how many to list (default 20)")
    s.add_argument("--venue"); s.add_argument("--year", type=int)
    s.add_argument("--days", type=int, help="only papers published in the last N days")
    s.add_argument("--since", help="only papers published on/after YYYY-MM-DD")
    s.set_defaults(f=cmd_queue)

    s = sp.add_parser("fulltext", help="download + convert PDFs to text for the top of the queue (or given ids)")
    s.add_argument("ids", nargs="*")
    s.add_argument("--limit", type=int, help="max papers (default: fetch_per_day in interests.toml)")
    s.add_argument("--venue"); s.add_argument("--year", type=int)
    s.add_argument("--days", type=int, help="only papers published in the last N days")
    s.set_defaults(f=cmd_fulltext)

    s = sp.add_parser("trend", help="share of papers per research area (areas.toml) across editions")
    s.add_argument("--area", nargs="*", help="only these areas")
    s.add_argument("--series", nargs="*", help="e.g. ICLR NeurIPS (default: main ML/CV/NLP/robotics venues)")
    s.add_argument("--from-year", type=int, default=2024)
    s.add_argument("--to-year", type=int, default=2026)
    s.set_defaults(f=cmd_trend)

    s = sp.add_parser("digest", help="write digests/<year>/<date>.md ranked by interests.toml")
    s.add_argument("--top", type=int, default=30)
    s.add_argument("--since", help="override cutoff (ISO time), default = previous digest")
    s.set_defaults(f=cmd_digest)

    s = sp.add_parser("cites", help="new papers citing the anchors in watch.toml (OpenAlex)")
    s.add_argument("--full", action="store_true", help="re-fetch all citing papers, not just the recent window")
    s.add_argument("--all", action="store_true", help="list every known citing paper, not just new ones")
    s.set_defaults(f=cmd_cites)

    s = sp.add_parser("oasearch", help="search ALL of OpenAlex (any venue/publisher; $0.001 per call), for novelty checks")
    s.add_argument("query", nargs="+")
    s.add_argument("--since", help="YYYY or YYYY-MM-DD")
    s.add_argument("--limit", type=int, default=15)
    s.add_argument("--cited", action="store_true", help="sort by citation count instead of relevance")
    s.set_defaults(f=cmd_oasearch)

    s = sp.add_parser("impact", help="citation count + OpenAlex id for papers (arXiv id, DOI or W id; free)")
    s.add_argument("ids", nargs="+")
    s.set_defaults(f=cmd_impact)

    s = sp.add_parser("download", help="download PDFs (by ids, or filtered)")
    s.add_argument("ids", nargs="*", help="paper ids, e.g. arxiv:2611.01234")
    for k in ("source", "venue", "year"):
        s.add_argument(f"--{k}")
    s.add_argument("--limit")
    s.set_defaults(f=cmd_download)

    s = sp.add_parser("rebuild", help="recreate database/papers.db from database/records/*.jsonl")
    s.add_argument("--fresh", action="store_true", help="delete the DB first")
    s.set_defaults(f=cmd_rebuild)

    s = sp.add_parser("stats")
    s.set_defaults(f=cmd_stats)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
