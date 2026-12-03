"""Git-tracked text records: the source of truth that `papers.db` can be rebuilt from.

database/records/arxiv/<YYYY>/<YYYY-MM-DD>.jsonl   one file per arXiv submission day
database/records/venues/<name>.jsonl               one file per venue in venues.toml (e.g. icml2024)

Each line is one paper (metadata only — no local paths). Lines are sorted by id and files are
merged, never truncated, so re-fetching only adds lines and git diffs stay small."""
import json
from pathlib import Path

from .db import ROOT

RECORDS = ROOT / "database" / "records"
FIELDS = ["id", "source", "venue", "year", "title", "authors", "abstract",
          "url", "pdf_url", "categories", "published"]


def arxiv_day_path(day):  # day: datetime.date
    return RECORDS / "arxiv" / f"{day.year}" / f"{day.isoformat()}.jsonl"


def venue_path(name):
    return RECORDS / "venues" / f"{name}.jsonl"


def read(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def merge_write(path: Path, papers):
    """Union `papers` with what's already in `path` (by id; newer metadata wins). Returns line count."""
    merged = {p["id"]: p for p in read(path)}
    for p in papers:
        old = merged.get(p["id"], {})
        # newer metadata wins, but never replace a known value with null (e.g. abstract skipped)
        merged[p["id"]] = {k: p.get(k) if p.get(k) is not None else old.get(k) for k in FIELDS}
    if not merged:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(merged[i], ensure_ascii=False) + "\n" for i in sorted(merged)))
    tmp.replace(path)
    return len(merged)


def all_files():
    return sorted(RECORDS.glob("arxiv/*/*.jsonl")) + sorted(RECORDS.glob("venues/*.jsonl"))
