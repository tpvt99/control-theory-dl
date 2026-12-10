---
name: daily-digest
description: Run the paperhub daily pipeline — test and repair the paper-fetching adapters, fetch new arXiv and venue papers, build the ranked digest, deep-read up to 20 gated papers in parallel, refine ideas, adjust/create/run cheap experiments (one per idea), and write Claude's notes and the world context. Use when the owner asks for the daily digest, "what's new today", "update papers", or to fetch/rank today's papers.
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
uv run python -m paperhub cites          # new papers citing the anchors in watch.toml (OpenAlex)
```

`cites` feeds the digest section "New papers citing watched anchors". A new paper citing the base paper or another
Track A anchor is the most likely scoop: read its abstract in step 5 and deep-read it if it does a direction's work.
OpenAlex editions (ICRA, IROS, RA-L, T-RO, CDC, ACC, TAC, Automatica) are synced by `sync --due`; papers there have a free
PDF only when an arXiv copy exists, so deep reads are limited to those. Mention the OpenAlex cost line only if it is
above $0.10.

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

## 5. Triage: abstracts, then pick the reading list

Read the top 30 entries, the topic counts, and keyword-scan every new paper (Lyapunov, certificate, barrier, reach-avoid, verification,
VLA, world model). Read `research/directions.md`. Put each paper in one tier:

- **Deep read** (at most 20, never padded): a paper qualifies if it (a) could scoop or change the status of a direction or backlog row,
  (b) claims a theorem or guarantee in the Track A area (control + learning, RL or optimization theory), (c) is a strong representative of
  the VLA / world-action trend (Track B candidate B4; at most 8 of the 20, so the trend stays covered without crowding out Track A), or
  (d) opens an area the owner does not track yet but should (say why). Papers outside the top 30 qualify too. Fewer qualifying papers
  means a shorter list.
- **Abstract only:** everything else.

A paper does a direction's planned work → **scoop alert**: deep-read it, and say so at the top of the report.
Check the "New papers citing watched anchors" section first: every entry there gets at least an abstract read.

## 6. Deep reads

Invoke the **`deep-read` skill** on the deep-read list. With more than 3 papers it switches to batch mode
(`.claude/skills/deep-read/batch-brief.md`): you download the PDFs, start one reader agent per paper (each follows `deep-read/SKILL.md`
and writes one note), then merge. The merge step handles repeats, backlog rows and the spot-check of the 1-2 most important papers.

## 7. Write Claude's notes in the digest

Replace the placeholder under `<!-- claude:notes -->` with:

- **Scoop alerts:** or "none", naming which directions were checked.
- **Highlights (5–8):** id plus 1–2 lines on what it does and why it matters for the owner's directions.
- **Patterns:** themes several papers share, named by id, with keyword counts where they help.
- **Idea seeds (2–4):** `question → why it may be open → which papers suggest it`, each a hypothesis. Each gets a backlog row
  (or updates one) in `research/directions.md`.
- **Deep reads done:** ids with the note path, one line each; mark which ones you spot-checked.

Wording follows the evidence: "the abstract claims" for abstract-only papers, "the reader reports" for batch notes you did not check,
"the paper states (p. N)" only for what you checked yourself. Numbers come from the papers or the tool.
A change of status for a direction or backlog row gets a dated line in the Direction log and a mention in the report.

## 7b. Ideas → experiments

Rules and layout: `experiments/README.md`. Experiments are per idea (backlog row), never per paper.
1. **Refine ideas first.** For each idea seed and each backlog row the deep reads touched: is it new, a sharper version of a
   row, or already answered by a paper or an experiment? Update the row, do not add near-duplicates. Before a new row
   becomes an experiment, run a quick novelty check (`paperhub search --any` plus up to 3 `paperhub oasearch` queries) and
   record the totals in the row.
2. **Existing experiments.** Read the index in `experiments/README.md` and every experiment that is not `dropped`. For each,
   ask whether today's papers change its assumptions, baselines, test systems or expected result. If so, edit its
   README (Setup or Next) and add a dated Changes line naming the paper id. If a paper already answers the
   question, mark it `dropped` with the reason, after the owner sees it in the report.
3. **New experiments.** At most 2 per day, only for rows that touch Track A, B4 or a direction and whose cheap test fits
   the rules. Create `experiments/<row>-<name>/README.md` with the hypotheses and their falsifying outcomes written
   before any run, status `proposed`, and add it to the index.
4. **Run the cheap ones.** CPU-only, no RL training, under 10 minutes: write `run.py`, run it, copy the numbers from
   `results/summary.md` into the README, and write the verdict. Then set the backlog row's status to "tested <date>: ..."
   and add a Direction-log line. Larger runs get `needs-owner` with the exact command and an estimated time.
   Cross-check every new script against one independent identity or a known value from a paper, as
   `I4-discount-lqr` does, and state that check in the README.
5. **Decide after every round** (stopping rules in `experiments/README.md`, "When to stop"): escalate one rung, or stop as
   answered / already known / not worth it. Novelty check before any escalation. At most 3 rounds per rung; never loop
   until a result looks positive.
6. Wording: results are "our experiment shows (exact setting)", never more general than the setting run.

## 8. Update the world context

Read the newest 7 files in `world-knowledge/daily/` and `world-knowledge/state.md`. Write `world-knowledge/daily/<today>.md` (at most 40 lines: notable ids with
one line each, patterns, changes for our directions, evidence level). Then revise `world-knowledge/state.md`: add what is new, note what is
rising or repeating across the last days, prune stale lines, keep it at 80 lines or fewer. Say in the report what changed.

## 9. Weekly (when the newest file in `world-knowledge/weekly/` is 7 or more days old, or missing)

- Write `world-knowledge/weekly/<today>.md` (at most 60 lines): what changed this week for each direction and candidate (A, B1-B4),
  the ideas that kept coming back, and the 3 notes from this week most worth the owner's study time.
- **Experiments:** for each one not `dropped`, is it still the cheapest test of its row? Park any untouched for 3 weeks, and any
  rung past 3 rounds or its time box without a decision (say what is still unclear); list the
  `needs-owner` ones with their commands, so the owner can schedule them.
- **Backlog hygiene:** keep about 25 live rows (not `parked` or `dropped`). Park rows untouched for 3 weeks, merge rows that turned out to
  ask the same question, and log each change.

## 10. Report back (short)

- scoop alerts first, if any
- digest path, how many new arXiv and venue papers; adapter health and any fix (file and what changed); venues missing or incomplete
- the deep-read table: papers grouped by theme, value for the owner, which ones you spot-checked
- backlog and direction changes; on weekly runs, the weekly file and the hygiene changes
- experiments: which were created, adjusted, run (one-line verdict each), and which wait for the owner (`needs-owner`)
- the 3 notes most worth reading today

## Tuning

If the owner says a paper is irrelevant, or says "more of X", edit the weights and keywords in
`interests.toml`. Keep the edit minimal, and tell them what you changed.
