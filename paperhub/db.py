import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "papers.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
  id TEXT PRIMARY KEY,          -- e.g. arxiv:2401.01234, pmlr:v235/abe24a, nips:2024/abc
  source TEXT NOT NULL,         -- arxiv | pmlr | nips | openreview | ...
  venue TEXT,                   -- e.g. ICML, NeurIPS, cs.LG
  year INTEGER,
  title TEXT NOT NULL,
  authors TEXT,
  abstract TEXT,
  url TEXT,
  pdf_url TEXT,                 -- NULL when paywalled / unavailable
  categories TEXT,
  published TEXT,
  pdf_path TEXT,                -- relative to repo root once downloaded
  added_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_venue_year ON papers(venue, year);
CREATE TABLE IF NOT EXISTS fetch_log (      -- one row per (source, day) fetched
  source TEXT, day TEXT, seen INTEGER, new INTEGER, ran_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (source, day)
);
"""


def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=120)   # wait out short write locks from a concurrent crawl
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def upsert(con, p: dict) -> bool:
    """Insert a paper; return True if new. For existing rows, only fill in a missing abstract.
    `added_at` may be given (rebuild uses the publication date so old papers don't look new)."""
    cols = ["id", "source", "venue", "year", "title", "authors", "abstract",
            "url", "pdf_url", "categories", "published"]
    if p.get("added_at"):
        cols.append("added_at")
    cur = con.execute("SELECT abstract FROM papers WHERE id=?", (p["id"],)).fetchone()
    if cur:
        if cur[0] is None and p.get("abstract"):
            con.execute("UPDATE papers SET abstract=? WHERE id=?", (p["abstract"], p["id"]))
        return False
    con.execute(f"INSERT INTO papers ({','.join(cols)}) VALUES ({','.join('?'*len(cols))})",
                [p.get(c) for c in cols])
    return True
