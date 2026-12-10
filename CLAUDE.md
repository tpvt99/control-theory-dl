# paperhub — personal paper knowledge base

Goal: track ML/AI/robotics/control papers, help the owner decide what to read, study the few that matter, and
find research directions (control + learning with guarantees, robot learning, RL/optimization theory; PhD path).
Workflow and file map: `README.md`. Command reference: `paperhub/README.md` (run everything as `uv run python -m paperhub <cmd>`).

## Hard rules
- **Never read, print, copy or search `.env`** (OpenReview login, OpenAlex key). `.claude/settings.json` blocks it; do not look for ways around it.
  If a command's output could contain credentials, filter it.
- **Never invent content.** If something is not in the paper, write "not stated". Don't cite papers or books from memory as if checked:
  cite only the paper's own references or papers found with `paperhub search` or `paperhub oasearch` (by id).
- You read abstracts or text; you did not re-derive proofs. Say what you verified and what you did not.
- Don't run `rebuild --fresh`, `sync` or `digest` while a fetch or `abstracts` crawl is running (shared database).
- Fetch on one machine at a time; `git pull` first. Commit only when asked; never push without asking.

## World context (memory across sessions)
The rolling summary below is loaded into every session:

@world-knowledge/state.md

- Before answering about trends, research ideas or "what's new", also read the newest 7 files in `world-knowledge/daily/`.
- After a digest, survey or deep read: write or extend `world-knowledge/daily/<today>.md` (at most 40 lines: new papers by id, patterns,
  what changed for our directions), then revise `world-knowledge/state.md`.
- `world-knowledge/state.md` stays at 80 lines or fewer: merge and prune, drop stale items, keep ids and evidence tags. Never present an abstract claim as verified.

## Research directions
`research/directions.md` holds the active directions, the **Idea backlog** and a log. `research/archive/first-step.md` is the original chat transcript; never edit it.
- **Every research suggestion you make** (digest, deep read, survey or chat) gets a backlog row in the same session, with source, status and a cheap test.
  If it already has a row, update that row. Do not merge different ideas.
- An idea becomes an active direction only after a novelty check (corpus, `paperhub oasearch` and web) and the owner's agreement. Then it may get `research/proposals/<name>.md`.
- Log every change of status and tell the owner. Keep `[topics.active_directions]` in `interests.toml` in sync with the active directions.
- Study advice goes in `research/study-roadmap.md`.
- Experiments are one per idea (backlog row), in `experiments/<row>-<name>/`; rules (hypotheses before running, what may run
  without asking) in `experiments/README.md`. Results update the row's status and the Direction log.

## Skills (loaded when triggered)
- `daily-digest`: "daily digest", "what's new", "update papers". Health checks, fetch, citation watch, digest, gated deep reads (up to 20, in parallel), ideas → experiments, notes, weekly synthesis.
- `deep-read`: "deep read X", "teach me / roadmap / how would I extend" a paper, "read today's papers". Writes `research/deepreads/...`.

## Questions about the corpus
"What is at ICML 2026 about segmentation?", "who works on X?": use `paperhub search` (filters `--venue --year --author`),
report the total and the per-venue counts, then group the top results into themes using only titles and abstracts.
Say how many you read. Counts come from the tool, never from memory.

Notes in `research/deepreads/` are what surveys and trend questions should read first; they come from full texts (`raw-data/fulltext/`, git-ignored).

For trend or "what is hot" questions: run `paperhub trend` (areas in `areas.toml`), quote its numbers, say the matching is keyword-based,
compare editions of the same series only, and write the result under `research/surveys/`. Label any candidate research idea as a hypothesis.

## Code conventions
- Adapters: `paperhub/sources/<kind>.py` with a pure `parse()` (tested offline in `tests/test_offline.py`), a network `fetch()`,
  a live `CHECK`, and `HAS_ABSTRACTS = True` if it delivers abstracts in bulk. Venue editions live in `venues.toml`.
- When a site changes layout: fix `parse()`, add a trimmed snippet of the new page shape to the tests, rerun tests and `check <kind>`.
- Source of truth is `database/records/**.jsonl` (git); `database/*.db` are rebuildable and ignored. Never write secrets into the repo.
- Be polite to sites: one connection, at least 1 s between requests, resumable jobs with a time budget.
