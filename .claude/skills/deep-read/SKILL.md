---
name: deep-read
description: Also use for "read today's papers" (pick up to 3 from `paperhub queue`). Read one paper in depth and write a study note covering its formal setup, theorems and assumptions, evidence audit, extension ideas, and a learning roadmap. Use when the owner asks to "deep read", "go deeper on", "teach me", "what can I learn from", "how would I extend", or "give me a roadmap for" a specific paper or a paper id.
---

# Deep read

Purpose: help the owner understand a paper well enough to build on it, not only to know what it says.
A deep read answers "how does it work, where is it weak, what can I do with it, and what must I learn first".

## 0. Find the paper

- "Read today's papers": run `uv run python -m paperhub queue`, pick up to 3 that matter for the active directions in `research/directions.md`,
  say why each was picked, and read them one at a time.

- By id: `uv run python -m paperhub paper <id> --download` (prints metadata, abstract, and where the PDF
  and deep-read note live; downloads the PDF if missing).
- By topic or title: `uv run python -m paperhub search "<words>" [--venue ICML --year 2026]`, show the owner
  the top few, and let them choose. Never pick for them when several fit.
- The note goes to the `deep-read:` path that `paper` prints (`research/deepreads/<source>/<venue>/<year>/<id>.md`).
  Create the folders. If that path shows `[exists]`, open the note first:
  - `status: done`: the paper is already read. Show the owner its "In short" lines and ask what to add (a section to deepen, a newer
    version, a related paper). Re-read the whole PDF only when the owner says "redo" or "re-read".
  - `status: short`: do the full deep read; it replaces the short note.

## 1. Read the PDF properly

Use the Read tool with `pages` (about 10 pages at a time). Read the whole body, including the
assumptions, the proofs or proof sketches, the experiment setup and the appendix tables. Not just the abstract.
Note page or equation numbers as you go; the note must cite them (`p.4, Thm 2`).

If the PDF cannot be read, or is a scan with no usable text, say so and stop. Don't write the note from the abstract.

## 2. Write the note (template below)

Rules that matter more than the format:

- **Say what you verified.** You read the paper; you did not re-derive its proofs. Never write "this is correct".
  Write "the authors prove ... (p.5); I followed the argument as far as ... and did not check ...". Fill the
  "Not verified" section honestly: it is the most useful section for the owner.
- **No invented facts.** Use only what the paper says. For related work and prerequisites, take references from
  *this paper's own bibliography* (cite them as "ref [12] in the paper") or from `paperhub search` results
  (cite paper ids). Do not cite books, papers, or results from memory as if you had checked them. You may say
  "a standard text on X would cover this", and mark it clearly as general knowledge.
- **Ideas are hypotheses.** Label each extension "hypothesis, unchecked". Say what would show it is already done
  (a concrete `paperhub search` you ran, with what it returned) and what is its cheapest falsifying experiment.
- **Write for the owner's goals** (read `research/directions.md` first; say which direction the paper affects and whether it changes any novelty status): learning-based control with guarantees, robot
  learning, RL and optimization theory, ending in strong theory plus simulation results and PhD applications.
  Link the paper to those where it honestly connects; if it doesn't, say so.
- At the end of the note, put a short block "Candidate research questions". Add each extension idea and candidate question to the
  Idea backlog in `research/directions.md` (or update its row).
- Plain words first, math second. Keep it under about 1,000 words plus equations. Short beats complete.

### Template

Front matter is YAML: put any value containing ": " or a quote in double quotes (escape an inner " as \"), or it will not parse.

```
---
id: <id>
title: "<title>"
venue: <venue year>
pdf: <path>
status: done
read: full text | "partial (say which sections)"
date: <today>
---
# <title>

> **In short:** (3 lines the owner can scan) what it does · the one thing to distrust · what it means for our directions (or "nothing").

## Why this paper (3 lines)
What question it asks, why anyone cares, and which of the owner's directions it touches.

## Formal setup
Notation and the problem as the authors state it: system / data / model class / objective, in math.
State the setting exactly (linear or nonlinear, discrete or continuous time, stochastic or deterministic,
finite or infinite horizon, what is learned and what is known).

## Main results
Each theorem or main claim: in words first, then the statement (page). What the bound or guarantee actually says,
which quantities appear in it, and where it is tight or loose according to the authors.
Proof idea in 2-3 sentences, if the paper gives one.

## Assumptions audit
| Assumption | Where used | Restrictive? | What breaks without it |
|---|---|---|---|
The rows where "restrictive" is yes are where follow-up work lives.

## Method in one pass
The algorithm in pseudocode or steps, and the single key trick that makes it work.

## Evidence audit
Environments / datasets, baselines, scale, number of seeds, simulation vs real. Do the experiments test the
theory's assumptions, or only show good numbers? Are baselines tuned fairly? Is code or data available (per the paper)?

## Not verified / uncertain
Everything you did not check or could not follow (proofs, appendix lemmas, numerical claims, anything in the
abstract the body does not support).

## Extension ideas (hypotheses, unchecked)
For each of 2-3 ideas:
- **Idea:** one sentence.
- **Why plausible:** which assumption or limitation it attacks.
- **Already done?** the searches you ran and what they showed (ids), or "not searched": local `paperhub search` (add
  `--any` for a broad query; plain search needs every word) and `paperhub oasearch` (all of OpenAlex, any publisher;
  at most 3 calls per idea, $0.001 each). Name the query and the total it returned.
- **Cheapest test:** the smallest experiment or calculation that would show it is wrong.

## Learning roadmap
What you must be comfortable with to work on this, ordered, each with how to check you have it
(e.g. "derive the Lyapunov decrease condition for X from scratch"). Sources: this paper's references and
`paperhub search` hits only, plus clearly marked general topics. End with a concrete 1-week plan:
which parts to read, what to derive by hand, what to implement from scratch and compare to the paper's numbers.

## Teach-back questions
5 questions the owner should be able to answer without looking, if they understood the paper.

## Related in the corpus
3-6 ids from `paperhub search`, one line each on how they relate (extends / contradicts / same setting).

## Candidate research questions
2-4 bullets, for the owner to judge.
```

## 2b. Update the world context

Extend `world-knowledge/daily/<today>.md` (40-line cap) with what this read changed for our directions and what the full text says about
the field beyond its abstract (tag [full]), then revise `world-knowledge/state.md` if it shifts the picture (80-line cap).
In batch mode the merge step does this once for the whole batch.

## 3. Report back (short)

Path of the note, the one-sentence takeaway, the two most important entries from "Not verified", and which
extension idea you find most promising and why. Ask whether to go deeper on a section, read a related paper next,
or turn the roadmap into a dated study plan.

## Notes with `status: short`

Older 200-word notes live in the same folder. A deep read of such a paper replaces the short note.

## If several papers are requested

Up to 3 papers: do them one at a time, each with its own note, then add a short comparison (setting, assumptions, results)
in the report, not in the notes. More than 3 (or a digest batch): follow `batch-brief.md` in this folder, which runs one reader per paper
in parallel and merges the results.
