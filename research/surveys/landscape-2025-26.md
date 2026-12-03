---
date: 2026-12-02
scope: 2025-2026 editions of ICLR, ICML, NeurIPS (2025), CVPR, CoRL, ACL, EMNLP, plus arXiv/TMLR/RSS/etc. for samples
method: keyword counts from `paperhub trend` (areas.toml) + titles of the top ~14 matches per area (not full texts)
status: map, not a verdict
---
# Landscape map, 2025-2026

**How to read this.** Counts are the share of each edition's papers whose title or abstract contains any of the area's
keywords (`areas.toml`). Keyword matching misses papers that use other words and catches some off-topic ones. I read only
abstracts and titles of samples; nothing here was checked against full papers. Compare editions of the same series; do not compare across series.
NeurIPS 2024 and some CVPR/ECCV 2024 abstracts are still downloading, so 2024 is mostly missing.

## Share of papers per area (%)
| area | ACL 25 | ACL 26 | CVPR 25 | CVPR 26 | CoRL 25 | ICLR 25 | ICLR 26 | ICML 25 | ICML 26 | NeurIPS 25 |
|---|---|---|---|---|---|---|---|---|---|---|
| llm_agents | 3.5 | 9.5 | 0.2 | 1.5 | 0.8 | 1.4 | 4.3 | 1.2 | 5.5 | 1.8 |
| self_improvement | 1.4 | 1.9 | 0.6 | 0.7 | 0.8 | 1.2 | 1.3 | 0.9 | 1.2 | 0.9 |
| reasoning_rl | 3.8 | 10.4 | 1.0 | 3.5 | 1.9 | 1.2 | 6.9 | 1.4 | 4.9 | 4.4 |
| hardness_limits | 0.7 | 0.3 | 1.4 | 0.8 | 1.1 | 2.7 | 3.0 | 5.0 | 3.5 | 4.9 |
| vision_3d | 0.0 | 0.0 | 16.0 | 12.4 | 9.5 | 3.3 | 3.3 | 1.1 | 1.8 | 4.1 |
| robot_learning | 0.2 | 0.5 | 1.3 | 3.1 | 43.7 | 1.4 | 2.7 | 1.1 | 2.0 | 1.8 |
| navigation_slam | 0.9 | 1.0 | 2.1 | 2.3 | 12.2 | 0.9 | 1.5 | 0.6 | 1.1 | 1.3 |
| efficient_edge | 5.2 | 5.8 | 8.0 | 8.8 | 3.8 | 7.1 | 8.0 | 7.1 | 7.8 | 6.5 |
| new_benchmarks | 7.0 | 10.6 | 3.9 | 5.6 | 3.4 | 4.2 | 6.2 | 2.6 | 5.0 | 2.4 |
| nlp_classic | 18.2 | 15.2 | 3.6 | 3.6 | 1.9 | 6.0 | 6.1 | 3.5 | 4.2 | 3.8 |

Edition sizes: ACL 1,699 / 2,296; CVPR 2,871 / 4,042; CoRL 2025 263; ICLR 3,703 / 5,351; ICML 3,330 / 6,552 (2025 / 2026).

## What the numbers say (and don't)
- **Fast-growing, crowded:** agents and reasoning roughly doubled or tripled from 2025 to 2026 (ICLR agents 1.4→4.3%, reasoning 1.2→6.9%;
  ACL 3.5→9.5% and 3.8→10.4%). Thousands of authors, many with large compute. Hard to stand out alone.
- **Steady, mid-size:** 3D vision (12-16% of CVPR, flat), efficient/on-device work (about 7-9% everywhere, stable).
- **Small but real:** self-improvement (about 1% of every venue, flat); hardness/limits, concentrated in learning-theory venues (ICML 3.5-5%,
  NeurIPS 4.9%), nearly absent at ACL/CVPR. *Caveat:* the hardness keywords include "lower bound", so this is mostly learning theory, not only NP-hardness.
- **Robot learning is its own world:** 44% of CoRL, 2-3% elsewhere. Navigation/mobile work is about 12% of CoRL and 1-2% elsewhere.
- **Benchmarks are everywhere** and growing (ACL 7→10.6%, ICLR 4.2→6.2%): a new benchmark alone is no longer a differentiator.

## What the top titles show (2026 samples, titles only)
- **Self-improvement:** mostly *LLM-agent* "self-evolving harness/skills" systems (Evo-Harness, TT-SI, GRASP, Agent0-VL).
  Rarer: theory (*On the Statistical Limits of Self-Improving Agents*, TMLR 2026), diagnosis (*Do Self-Improving Vision-Language Agents Really Learn to See?*,
  arXiv 2026), and embodied (*Self-Improving Embodied Agents: From Virtual to Real Worlds*, arXiv 2026).
- **Hardness:** real complexity results exist at all venues (*Symbolic Regression is NP-hard*, TMLR; *Parameterized Hardness of Zonotope Containment
  and Neural Network Verification*, ICLR 2026; *On the Hardness of RL with Transition Look-Ahead*, AISTATS 2026; *Limits of Adaptation in Multitask Learning*, ICML 2026).
  Mostly pure-theory authors.
- **Mobile / household robots:** many embodied-navigation systems at CVPR/ICLR/ICML 2026, plus evaluation-style papers on arXiv
  (*Benchmarking Obstacle-Conditioned Safety in Household Robot Navigation*; *Do VLA Foundation Models Generalize to Mobile Robot Navigation?*;
  *On Shaky Ground: Non-Rigid Base Effects in Mobile Manipulation*). **So the evaluation niche there is already being worked on.**
- **On-device:** dominated by LLM serving and quantization; robotics-specific on-device perception/planning is rare in this sample.

## Candidate directions for you (hypotheses, unchecked)
Context used: robotics engineer on home vacuum robots, about 12 h/week, no collaborator, theory still developing, PhD application around Dec 2027.
Rule of thumb: a narrow *question* beats a new system or benchmark.

1. **Failure analysis of embodied-navigation / VLA models under home-robot conditions** (low obstacles, cables, reflective floors, clutter), using
   public simulators/datasets and existing pretrained models. *Edge:* you know which conditions matter in real homes. *Compute:* evaluation only.
   *Risk:* closest existing work is above; a novelty check is the first step. *Warning:* do not use employer data or internal know-how without
   written permission; keep it to public data and simulation.
2. **Small-scale diagnosis of self-improvement loops** on tasks with checkable answers, using small open models: when does a self-improving loop
   drift or collapse (cf. the "evidence drift" paper)? *Fit:* self-improvement is about 1% of papers, but the "statistical limits" paper shows a theory side you can grow into.
   *Compute:* needs a GPU or paid API; unknown for you. *Risk:* crowded in agents; stay with a measurable failure mechanism.
3. **A hardness/limits result for a robotics-flavored learning problem** (for example, what is provably hard about learning from demonstration
   for coverage or navigation?). *Fit:* the "foundation via theory" goal. *Risk:* highest barrier for you now; treat as a 12-month learning track, not the first paper.
4. **Efficient on-device perception for low-power robots**, measured on real constrained hardware. *Edge:* your hardware access, if employer rules allow.
   *Risk:* crowded at the LLM level; narrow it to robot perception.

My ranking for a first paper, given the constraints: 1 or 2, with 3 as a parallel learning track. This is a judgment from abstracts, not a verified result.

## Suggested next 4 weeks
1. Pick one of 1/2 (or tell me otherwise). I run a novelty check: `search` plus reading the 5-8 closest abstracts, then full notes for the closest.
2. `read-queue` with filters on that area: about 20 cards a week for me; you read 3-4 cards per weekday (about 1 h).
3. Weekend (5 h): one `deep-read` per week, then derive or reproduce what its roadmap asks.
4. After 4 weeks: decide go/no-go on one concrete, falsifiable question, with a baseline you can run.
