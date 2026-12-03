"""Fill in missing abstracts by fetching each paper's own page (CVF, ECCV, papers.nips.cc).

Politeness design (these venues publish once a year, so this is a one-time backfill + a small
top-up per new edition, never a daily job):
  * one connection, DELAY seconds between requests, descriptive User-Agent, honours robots.txt
    (none of these sites sets a crawl delay);
  * time budget per run (--budget), so a 5-hour backfill is spread over several short runs;
  * resumable: only papers still lacking an abstract are fetched; progress is saved to database/records/
    every SAVE_EVERY papers, so an interrupted run loses almost nothing;
  * pages with no abstract are remembered in database/records/abstract_misses.txt (never retried);
  * stops by itself after MAX_FAIL consecutive failures instead of hammering a struggling site.
"""
import time

from . import db, store, venues
from .http import get
from .sources import KINDS

DELAY = 1.0
SAVE_EVERY = 25
MAX_FAIL = 8
MISSES = store.RECORDS / "abstract_misses.txt"


def load_misses():
    return set(MISSES.read_text().split()) if MISSES.exists() else set()


def pending(con, venue=None, misses=frozenset()):
    """Papers lacking an abstract whose source adapter can parse one, newest edition first."""
    sources = [k for k, m in KINDS.items() if hasattr(m, "parse_abstract") and not getattr(m, "HAS_ABSTRACTS", False)
               and k not in ("rss", "jmlr")]   # rss/jmlr fetch abstracts inline during sync
    q = (f"SELECT * FROM papers WHERE abstract IS NULL AND url IS NOT NULL "
         f"AND source IN ({','.join('?' * len(sources))})")
    args = list(sources)
    if venue:
        q += " AND venue=?"
        args.append(venue)
    q += " ORDER BY year DESC, venue, id"
    return [r for r in con.execute(q, args) if r["id"] not in misses]


def run(con, venue=None, budget_s=1800, limit=None, delay=DELAY, log=print):
    todo = pending(con, venue, load_misses())
    if limit:
        todo = todo[:limit]
    log(f"{len(todo)} papers without abstract" + (f" ({venue})" if venue else "")
        + f"; ~{len(todo) * delay / 60:.0f} min at {delay}s/request; budget {budget_s / 60:.0f} min")
    t0, done, fails, misses_new = time.time(), 0, 0, []
    dirty = {}   # record file -> papers to merge on next save

    def save():
        for path, ps in dirty.items():
            store.merge_write(path, ps)
        dirty.clear()
        con.commit()
        if misses_new:
            MISSES.parent.mkdir(parents=True, exist_ok=True)
            with MISSES.open("a") as f:
                f.write("".join(i + "\n" for i in misses_new))
            misses_new.clear()

    try:
        for r in todo:
            if time.time() - t0 > budget_s:
                log("time budget used up; run again to continue")
                break
            try:
                page = get(r["url"], delay=delay, tries=3).text
                fails = 0
            except Exception as e:
                fails += 1
                log(f"  fail {r['id']}: {type(e).__name__}")
                if fails >= MAX_FAIL:
                    log(f"{MAX_FAIL} failures in a row: site struggling or layout changed; stopping")
                    break
                continue
            ab = KINDS[r["source"]].parse_abstract(page)
            if ab:
                con.execute("UPDATE papers SET abstract=? WHERE id=?", (ab, r["id"]))
                path = store.venue_path(venues.record_name(r["venue"], r["year"]))
                dirty.setdefault(path, []).append({"id": r["id"], "abstract": ab})
            else:
                misses_new.append(r["id"])
            done += 1
            if done % SAVE_EVERY == 0:
                save()
                log(f"  {done}/{len(todo)} done ({done / (time.time() - t0) * 60:.0f}/min)")
    finally:
        save()
    left = len(pending(con, venue, load_misses()))
    log(f"fetched {done} pages; {left} papers still without abstract")
    return done, left
