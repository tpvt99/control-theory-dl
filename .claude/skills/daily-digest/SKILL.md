---
name: daily-digest
description: Run the paperhub daily pipeline — test and repair the paper-fetching adapters, fetch new arXiv and venue papers, build the ranked digest, and write Claude's notes (highlights, patterns, idea seeds). Use when the owner asks for the daily digest, "what's new today", "update papers", or to fetch/rank today's papers.
---

# Daily digest

Run from the repo root. Work through the steps in order; each step says what to do on failure.
Read `CLAUDE.md` first if you haven't this session; the file layout is in `README.md`, the commands in `paperhub/README.md`.

## 1. Health: tests, then live adapter checks

```
uv run python -m unittest discover -s tests
uv run python -m paperhub check
```

`check` fetches one reference edition per adapter (`CHECK` in `paperhub/sources/<kind>.py`), and
validates the count, the fields and one sampled PDF. Results go to `database/health.json`, and the digest
shows them.

If an adapter FAILs, find out why before you change any code:
- **Site down** (timeouts, 5xx, DNS): don't touch the code. Note it and continue.
- **Layout changed** (0 papers, fields missing, or the PDF link isn't a PDF): download the page
  into the scratchpad with `curl`, compare it to the parser, and fix `parse()` in
  `paperhub/sources/<kind>.py`. Add a trimmed snippet of the new page shape to
  `tests/test_offline.py`. Re-run the unit tests and `uv run python -m paperhub check <kind>` until both
  pass.
- **Hang or very slow:** suspect regex backtracking on a page with no closing tags (JMLR had
  this). Split the page into chunks instead of matching whole entries.
- If a fix needs more than a focused attempt, stop. Skip that venue for today, and report it
  as broken with the error.

## 2. Fetch

```
uv run python -m paperhub arxiv          # catch-up from the last fetched day (3-day overlap)
uv run python -m paperhub sync --due     # venue editions that are new, incomplete or periodic
```

`sync` prints `!!` when a result fails validation, for example fewer papers than `min_papers`.
If the adapter is healthy, the proceedings are usually just incomplete (e.g. NeurIPS before
papers.nips.cc fills in), so mention it and don't "fix" anything. ICLR and TMLR fail without
OpenReview credentials. That is expected, so mention it only once.

If `paperhub venues` (step 3) shows `ABSTRACTS <year>: n%` for a new edition (CVF, ECCV and
papers.nips.cc list pages carry no abstracts), run `uv run python -m paperhub abstracts --venue <SERIES> --budget 20m`.
It crawls one page per second, resumes where it stopped, and saves as it goes. These venues are
yearly, so spread a big backfill over several runs; never run it in parallel with another sync.

## 3. Coverage

```
uv run python -m paperhub venues
```

For each `MISSING <year>?`, check whether that edition is actually published:
- PMLR index: https://proceedings.mlr.press/
- CVF: `openaccess.thecvf.com/<CONF><year>`
- ACL Anthology XML: `raw.githubusercontent.com/acl-org/acl-anthology/master/data/xml/<year>.<venue>.xml`
- RSS: `roboticsproceedings.org/rssNN`
- ecva.net papers.php for ECCV

If it is published, add the edition to `venues.toml` and run `uv run python -m paperhub sync <SERIES>:<year>`.
If it isn't, leave it. Don't guess volume numbers: confirm them on the site.

## 4. Build the digest

```
uv run python -m paperhub digest
```

This writes `digests/<year>/<date>.md`, with the top 30 arXiv papers ranked by `interests.toml`,
new venue papers, topic counts and everything else folded by category. Papers that arrived since
the previous digest roll in automatically, so missed days are covered.

## 5. Write Claude's notes in the digest

Read the top ~30 entries and the topic counts. Read `research/directions.md`: for each paper that touches a candidate direction (1a/1b/1c/2/3 or newer), say so in the notes and flag it
as a **scoop alert** if it does what a direction plans to do. If new papers change the status of a direction or a backlog idea, update
`research/directions.md`, add a dated line to its Direction log, and tell the owner in the report. Then replace the placeholder line under
`<!-- claude:notes -->` in the digest with these sections:

- **Highlights (5–8):** paper id plus 1–2 lines on what it does and why it matters for the owner's
  directions (control + learning, robot learning, RL and optimization theory).
- **Patterns:** themes that several of today's papers share. Name the papers. Make only claims the
  titles and abstracts support.
- **Idea seeds (2–4):** `question → why it may be open → which papers suggest it`. Label each
  one as a hypothesis to check. Most will turn out to be done already or trivial.
  Add each to the Idea backlog in `research/directions.md` (or update its row).
- **Suggested deep reads (3–5 ids):** the papers worth a deep read.

Rules: you have only read abstracts, so say "the abstract claims", never "the paper shows".
Don't invent results or numbers.

## 5b. Update the world context

Read the newest 7 files in `world-knowledge/daily/` and `world-knowledge/state.md`. Write `world-knowledge/daily/<today>.md` (at most 40 lines: notable ids with
one line each, patterns, changes for our directions, evidence level). Then revise `world-knowledge/state.md`: add what is new, note what is
rising or repeating across the last days, prune stale lines, keep it at 80 lines or fewer. Say in the report what changed.

## 6. Deep reads (only if the owner asks)

Use the `deep-read` skill, one paper at a time.

## 7. Report back (short)

- digest path, how many new arXiv and venue papers
- adapter health, and any fix you made (file and what changed)
- the top 5 papers, one line each
- venues missing or incomplete
- ask which suggested deep reads to do

## Tuning

If the owner says a paper is irrelevant, or says "more of X", edit the weights and keywords in
`interests.toml`. Keep the edit minimal, and tell them what you changed.
