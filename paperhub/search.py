"""Full-text search over title + abstract + authors (SQLite FTS5).

The index lives in its own file, database/search.db, built from papers.db and rebuilt automatically
whenever papers.db has changed (new papers or new abstracts). Keeping it separate means building it
never takes a write lock on papers.db, so it is safe while a fetch or abstract crawl is running.
Words match exactly (plus prefixes, so "segmentation" also finds "segmentations"): Porter stemming was
tried and rejected because it folds "segmentation" into "segment" and floods results with unrelated
chain-of-thought "segments" papers. Ranking is BM25 with title matches weighted above abstract matches."""
import os
import re
import sqlite3

from . import db

SEARCH_DB = db.ROOT / "database" / "search.db"
WEIGHTS = (10.0, 1.0, 2.0)   # title, abstract, authors


def signature(con):
    n, a, last = con.execute("SELECT COUNT(*), COUNT(abstract), COALESCE(MAX(added_at), '') FROM papers").fetchone()
    return f"v2|{n}|{a}|{last}"   # v2 = exact-word tokenizer; bump to force a rebuild after format changes


def build(src, path):
    """(Re)create the FTS index at `path` from the papers table of connection `src`."""
    # One temp file per process: parallel readers may rebuild at the same time, and a shared temp file
    # let one build delete or overwrite another's ("disk I/O error"). The final replace is atomic.
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_name(f"{path.stem}.{os.getpid()}.tmp")
    tmp.unlink(missing_ok=True)
    out = sqlite3.connect(tmp)
    out.executescript("""
        CREATE VIRTUAL TABLE papers_fts USING fts5(
            title, abstract, authors,
            id UNINDEXED, venue UNINDEXED, year UNINDEXED, source UNINDEXED, url UNINDEXED,
            tokenize='unicode61 remove_diacritics 2');
        CREATE TABLE meta (signature TEXT);""")
    out.executemany(
        "INSERT INTO papers_fts (title, abstract, authors, id, venue, year, source, url) VALUES (?,?,?,?,?,?,?,?)",
        ((r["title"], r["abstract"], r["authors"], r["id"], r["venue"], r["year"], r["source"], r["url"])
         for r in src.execute("SELECT * FROM papers")))
    out.execute("INSERT INTO meta VALUES (?)", (signature(src),))
    out.commit()
    out.close()
    tmp.replace(path)


def open_index(src, path=SEARCH_DB):
    """Open the index, rebuilding it first if papers.db changed since it was built."""
    want = signature(src)
    if path.exists():
        con = sqlite3.connect(path)
        try:
            if con.execute("SELECT signature FROM meta").fetchone()[0] == want:
                con.row_factory = sqlite3.Row
                return con, False
        except sqlite3.Error:
            pass
        con.close()
    build(src, path)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    return con, True


def to_match(query, any_word=False, author=None):
    """User text -> FTS5 MATCH string. Words are AND-ed (or OR-ed); "quoted phrases" stay phrases;
    FTS syntax characters in the input can never break the query."""
    terms = [m.group(1) or m.group(2) for m in re.finditer(r'"([^"]+)"|(\S+)', query or "")]
    parts = []
    for t in terms:
        words = re.findall(r"\w+", t)
        if len(words) == 1:   # single word: allow suffixes (plurals); phrases stay exact
            parts.append(f'"{words[0]}"' + ("*" if len(words[0]) >= 4 else ""))
        elif words:
            parts.append('"' + " ".join(words) + '"')
    q = (" OR " if any_word else " AND ").join(parts)
    if any_word and len(parts) > 1:
        q = f"({q})"
    if author:
        aw = re.findall(r"\w+", author)
        if aw:
            clause = '{authors} : "' + " ".join(aw) + '"'
            q = f"{q} AND {clause}" if q else clause
    return q


def search(con, query, venue=None, year=None, source=None, limit=20, any_word=False, author=None):
    """Returns (total, per_edition_counts, top_rows)."""
    match = to_match(query, any_word, author)
    if not match:
        return 0, [], []
    where, args = "papers_fts MATCH ?", [match]
    for col, val in (("venue", venue), ("year", year), ("source", source)):
        if val is not None:
            where += f" AND LOWER({col}) = LOWER(?)" if col != "year" else f" AND {col} = ?"
            args.append(val)
    counts = con.execute(
        f"SELECT venue, year, COUNT(*) n FROM papers_fts WHERE {where} GROUP BY venue, year ORDER BY n DESC",
        args).fetchall()
    rows = con.execute(
        f"SELECT id, title, authors, venue, year, url, "
        f"snippet(papers_fts, 1, '[', ']', ' … ', 28) AS snip, bm25(papers_fts, {WEIGHTS[0]}, {WEIGHTS[1]}, {WEIGHTS[2]}) AS score "
        f"FROM papers_fts WHERE {where} ORDER BY score LIMIT ?", args + [int(limit)]).fetchall()
    return sum(r["n"] for r in counts), counts, rows
