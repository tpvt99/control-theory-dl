# paperhub

My research workspace: follow new papers, study the few that matter, find a question, test it.
Claude Code does the fetching and drafts the notes. I do the understanding, the decisions and the research.

## How to do research here

| Step | I say to Claude | Output | My job |
|---|---|---|---|
| 1. Intake | "daily digest" | `digests/` (papers stored in `database/`) | skim the highlights, about 20 minutes |
| 2. Big picture | (updated by Claude after a digest, survey or deep read) | `world-knowledge/` | read `state.md` weekly |
| 3. Questions | "log this idea", "has this been done?" | `research/directions.md` | choose what to pursue |
| 4. Study | "deep read <paper>", "read today's papers", "survey <topic>" | `research/deepreads/`, `research/surveys/` | derive and reproduce, not only read |
| 4b. Test | (daily digest step 7b, or "test idea I<n>") | `experiments/` | run the `needs-owner` ones; read verdicts |
| 5. Propose | "write a proposal for <idea>" | `research/proposals/` | try to prove the idea wrong |
| 6. Build | "set up the full experiment for <proposal>" | `experiments/<row>-<name>/` (larger, `needs-owner`) | run it, check the numbers, write |

**An idea moves forward only through gates:** backlog -> novelty check (corpus and web) -> active direction (my decision)
-> one-page proposal -> cheapest experiment -> paper.

**Weekly rhythm (about 12 h):** 3 weekdays studying, 2 weekdays on papers, 5 h at the weekend (3 h exercises and code, 2 h research).
Plan and progress log: `research/study-roadmap.md`.

**Rules for myself**
- One active research question at a time per track. The backlog can be long; the active list cannot.
- A topic counts as learned only after an exercise or code from a blank page.
- Claude's notes are not verified results. Check by hand any theorem I build on.
- Public data and code only; nothing from my employer without permission.

## Structure

```
digests/            new papers, ranked, one file per run
world-knowledge/    rolling summary of the field (state.md), daily notes and weekly syntheses
experiments/        one folder per idea (backlog row): hypotheses, run.py, generated results; index in experiments/README.md
research/
  directions.md     active directions, idea backlog, decision log   <- start here
  study-roadmap.md  what to learn, in what order
  deepreads/        one note per paper
  surveys/          one report per topic question
  proposals/        one page per idea that passed a novelty check
  archive/          the original planning chat
database/           records/ = the papers (in git); the rest is rebuilt from them
raw-data/           downloaded PDFs and text (not in git)
paperhub/, tests/   the tool and its checks; command reference in paperhub/README.md
interests.toml      what the digest ranks highly   (venues.toml, areas.toml: venues and trend areas)
```

## Commands I may need

```bash
uv sync                                       # install, on a new machine
uv run python -m paperhub rebuild --fresh     # build the local database, on a new machine
uv run python -m paperhub search <words>      # find papers
uv run python -m paperhub paper <id>          # show one paper
```

Optional OpenReview login (ICLR, TMLR): type `OPENREVIEW_USER=` and `OPENREVIEW_PASS=` lines into `.env` yourself.
It is not committed, and Claude is blocked from reading it.

Fetch on one machine at a time: `git pull` before, commit after.
