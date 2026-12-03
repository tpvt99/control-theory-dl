# paperhub tool reference

For Claude, or when you want to run something by hand. The research workflow is in the top-level `README.md`.

## Commands

Run as `uv run python -m paperhub <command>`.

| Command | Purpose |
|---|---|
| `arxiv` | Catch up from the last fetched day (3-day overlap, because papers reach the API about a day late). `--day monday`, `--from 2026-11-01 --to 2026-11-15`, `--status`, `--dry-run` |
| `sync [ICML \| ICML:2025] [--due]` | Fetch venue editions from `venues.toml`. `--due` = only new, incomplete or periodic ones |
| `venues` | Coverage: what is synced, LOW, MISSING, lacking abstracts, or has no adapter |
| `check [kind]` | Live health check: fetches one reference edition per site adapter, validates fields, samples a PDF |
| `abstracts [--venue CVPR] [--budget 30m]` | Fetch missing abstracts page by page (CVF, ECCV, papers.nips.cc). 1 request/s, resumable |
| `queue [--venue X --year Y --days N --show N]` | The best unread papers (`T` = full text ready) |
| `fulltext [ids] [--limit N --venue X --days N]` | Download PDFs and convert to text for the top of the queue (default `fetch_per_day`) |
| `trend [--area X --series ICLR ICML --from-year 2025]` | Share of each venue edition's papers matching a research area (`areas.toml`); compares editions of the same series; skips editions with <90% abstracts |
| `digest` | Write the ranked digest since the previous one |
| `search words... [--venue ICML --year 2026 --author "Name" --any]` | Full-text search of titles, abstracts, authors; shows counts by venue and year |
| `paper <id> [--download]` | One paper: metadata, abstract, where its PDF and deep-read note live |
| `download [ids...] [--venue ICML --year 2026 --limit N]` | Download PDFs |
| `rebuild [--fresh]` | Recreate `database/papers.db` from `database/records/` |
| `stats` | Paper and abstract counts per venue |

Tests: `uv run python -m unittest discover -s tests`.

## Venues

Edit `venues.toml`: each venue has frequency, expected release month, sanity floor and its editions. `venues` flags
`MISSING <year>?` when an edition should be out.

| Daily | Weekly / monthly | Yearly (or every two years) |
|---|---|---|
| arXiv: cs.LG cs.AI cs.RO cs.CL cs.CV stat.ML eess.SY math.OC | TMLR, JMLR | NeurIPS, ICML, ICLR, AISTATS, UAI, COLT, L4DC, CoRL, RSS, CVPR, ICCV, ECCV, WACV, ACL, EMNLP, NAACL, EACL, Findings |

Not covered (paywalled or no adapter yet): ICRA, IROS, CDC, ACC, IEEE TAC, Automatica, T-RO, AAAI, IJCAI. Much of that work
is on arXiv. ICLR has full abstracts and reviews only through OpenReview; `proceedings.iclr.cc` gives titles and PDFs
without login.

## Pacing the reading

`fetch_per_day` in `interests.toml` limits how many PDFs are downloaded and converted per run. Deep reads are the costly
part (roughly 25-40k tokens of text per paper, more for long ones), so ask for at most 3 at a time.

## Working on several machines

Everything that matters is in git except secrets, indexes and downloads (`raw-data/`). On a new machine: clone, `uv sync`, create your own `.env`,
`rebuild --fresh`. Fetch on **one machine at a time** (`git pull` first, commit after): two machines writing the same
day's arXiv file will conflict.

## Troubleshooting

- **A site adapter FAILs in `check`:** if the site is down, wait. If its layout changed, ask Claude to fix the parser (the skill does).
- **Crawl or fetch stopped:** rerun the same command; both resume.
- **`database is locked`:** another fetch or crawl is writing; wait and retry. Avoid `rebuild` while one is running.
- **Search index looks stale:** it rebuilds itself when the database changes.
