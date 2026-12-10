# Batch deep reads (many papers in parallel)

Used by `daily-digest` step 6, or when the owner asks for several deep reads at once. You (the main session) prepare the batch,
start one reader per paper, then merge. Readers only write their own note; you own every shared file.

## 1. Prepare (main session)
1. Drop already-read papers: an id whose note exists with `status: done` (`paperhub paper <id>` prints `deep-read: ... [exists]`), or
   that a reader in this session is still working on (see the ledger). List the dropped ids in the report. Re-read one only when the owner
   says "redo" or "re-read" for it. Notes with `status: short` stay in the batch: the deep read replaces them.
2. Download every remaining PDF yourself, one at a time, so the site sees one connection:
   `for id in <ids>; do uv run python -m paperhub paper $id --download; sleep 1.5; done`. Confirm each PDF exists.
3. Keep a ledger at `<scratchpad>/deepread-ledger.md`: one line per started and per finished reader (id, read status, takeaway, gaps, questions).
   It survives context compaction; the readers' reports do not.

## 2. Start readers
One `general-purpose` agent per paper, `run_in_background: true`. The session runs at most 20 at once. When the limit refuses a launch,
start the next paper each time a reader finishes. Prompt for each reader:

> Deep-read paper `<id>` ("<title>"). Repo root: /home/tbaphong/a-control-theory-AI-paper.
> Read `CLAUDE.md`, `.claude/skills/deep-read/SKILL.md` and (read-only) `research/directions.md` first, then follow the
> deep-read skill's template and rules. The PDF is already at `raw-data/pdfs/<source>/<venue>/<year>/<num>.pdf`; read the whole body and
> appendix with Read `pages` (~10 at a time). If it is a thesis or longer than ~60 pages, read the introduction, contribution chapters and
> conclusions and set `read: partial (...)`. Write only your note at the `deep-read:` path that `paperhub paper <id>` prints.
> Cite related work only from `uv run python -m paperhub search` results (local; `--any` for broad queries),
> `uv run python -m paperhub oasearch` results (all of OpenAlex; at most 3 calls) or the paper's bibliography.
> Your one note is the only file you write. Shared files (`research/directions.md`, `world-knowledge/`, digests, `interests.toml`)
> stay untouched, and so does the network apart from `paperhub oasearch`: the main session merges, and the PDF is already local.
> Final reply, at most 250 words: (1) note path and read status, (2) one-sentence takeaway, (3) the two most important
> "Not verified" items, (4) which direction or backlog row it touches and whether it is a scoop (yes/no, why),
> (5) 1-3 candidate questions, each marked "new" or "matches I<n>".

## 3. Merge (main session, after every reader has reported)
1. Check that every note exists, has `status: done`, and that its front matter parses as YAML
   (`uv run --with pyyaml python -c "import sys,yaml; [yaml.safe_load(open(f).read().split('---')[1]) for f in sys.argv[1:]]" <notes>`);
   quote any value with ": " that breaks it.
2. **Repeats:** an idea proposed by 3 or more readers (or seen in 3+ digests or notes) gets a crowding check (`paperhub search --any` and `paperhub oasearch`, 2-3 queries each)
   before any backlog row is added or kept. Record what it found in the row's status (example: I23 on 2026-12-07).
3. Backlog: update existing rows (new source, status) before adding new ones. Add rows only for ideas that touch a direction, Track A/B or
   a candidate; list off-track ideas in the log line instead. One log line for the whole batch.
4. **Spot-check:** for the 1-2 papers that matter most, open the PDF yourself at the key theorem or table and check the reader's claim.
   Fix the note if it is wrong, and say in the report what you checked.
5. **World context:** extend `world-knowledge/daily/<today>.md` (40-line cap) with two kinds of lines: what changed for our directions,
   and what the full texts say about the field that the abstracts did not (findings, recurring weaknesses, crowded areas), tagged
   [full] and "readers' reports" unless you checked them. Then revise `world-knowledge/state.md` (80-line cap). Inside `daily-digest`, step 8
   does this; do it here only for a batch run on its own.
6. Report: a table grouping the papers by theme with value for the owner, then what changed in the backlog, directions and world context.
