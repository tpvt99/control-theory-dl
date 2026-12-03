"""Area trends: share of each edition's papers that match an area's keywords (from areas.toml).

Share = matches / papers in that edition. Only editions whose abstracts are >= 90% present are used,
because titles alone would undercount. Compare editions of the same series (ICLR 2025 vs 2026), not across series."""
import tomllib

from . import search
from .db import ROOT

MIN_ABSTRACT = 0.9


def load_areas():
    return tomllib.loads((ROOT / "areas.toml").read_text())["areas"]


def usable_editions(con):
    """({(venue, year): n_papers}, [(venue, year) skipped]) for non-arXiv editions; an edition is usable
    when it has >= 100 papers and >= 90% of them have an abstract."""
    ok, skipped = {}, []
    for r in con.execute("SELECT venue, year, COUNT(*) n, COUNT(abstract) a FROM papers "
                         "WHERE source != 'arxiv' GROUP BY venue, year"):
        if r["n"] >= 100 and r["a"] >= MIN_ABSTRACT * r["n"]:
            ok[(r["venue"], r["year"])] = r["n"]
        else:
            skipped.append((r["venue"], r["year"]))
    return ok, skipped


def area_counts(idx, terms):
    """{(venue, year): matches} using the FTS index; terms OR-ed."""
    _, counts, _ = search.search(idx, " ".join(terms), any_word=True, limit=0)
    return {(c["venue"], c["year"]): c["n"] for c in counts}
