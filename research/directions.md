# Research directions (living file)

The one place for what to research. It began as a section of `research/archive/first-step.md` (the original chat transcript, kept unchanged).
Claude may revise this file; every change goes in the Direction log at the bottom.

**How an idea moves:** any suggestion -> a row in the **Idea backlog** -> novelty check (corpus and web) -> **active direction** (only if the owner agrees)
-> `research/proposals/<name>.md` -> code in `experiments/`.

## Where things stand
- **You:** robotics engineer (home vacuum robots), about 12 h/week (1 h weekdays, 5 h weekends), one Quadro RTX 5000 (16 GB, from memory) and a budget of
  about $50-100/month for rented compute, no collaborator yet, theory still developing. Target: a first paper on arXiv by about Oct 2027 for PhD applications around Dec 2027.
- **Does the original transcript still fit?** Mostly yes: directions A (certificates) and C (imitation as control) are exactly where the corpus shows activity.
  Two things changed: you now say your theory is not yet strong, so B (non-asymptotic) and E (behavioural theory) drop in priority for a *first* paper (keep as a learning track);
  and your interests are broader than control. The four-question test (falsifiable in sim / named gap / not won by scale / your edge) is kept and applied below.
- **Not verified:** the paper claims in the transcript (e.g. Simchowitz et al., Cole et al.) were checked only for *existence* in the corpus (COLT 2025 `pmlr:v291/simchowitz25a`,
  NeurIPS 2025 `openreview:TVD7cVIPCp`), not for what they prove.

## Candidate first-paper directions (novelty check of 2026-12-02)
Method: `paperhub search` on the corpus (recent venues only), web search, and a read of the latest arXiv version (v4, Jan 2026) of the base paper. Exhaustive it is not.
All items are hypotheses.

**Base paper:** `openreview:N67DlqK5C4`, Long, Cortes, Atanasov, "Certifying Stability of RL Policies using Generalized Lyapunov Functions" (NeurIPS 2025; arXiv 2505.10947).
My deep read: `research/deepreads/openreview/NeurIPS/2025/N67DlqK5C4.md`.

| # | Direction | Compute | Novelty check (what I found) | Status |
|---|---|---|---|---|
| 1a | Does "S inside ROA" (Thm 6.2) need forward invariance? Counterexample search, then a corrected statement + proof | tiny (1-D/2-D systems) | v4 still states Thm 6.2 without forward invariance and Appendix A still claims the norm decreases "by construction" (agent read, ~90% verbatim). No counterexample found in web search or corpus. Related proofs of forward invariance exist elsewhere (Zubov-sampling paper, `openreview:IT12Radlnq`) | **open as far as I can tell**; may be my misreading, so the first step is to check the argument by hand |
| 1b | Ablation: does the RL value function matter in the nonlinear certificate, vs a plain network? | small (their runs: 40 min to 4 h on a 4090) | v4 Section 5 has no such ablation and no M=1 baseline for the RL policies (Table 3 M=1 is for joint synthesis only). MSACL (arXiv 2512.24955), read in full 2026-12-03 (`research/deepreads/arxiv/arXiv/2025/2512.24955.md`): separate Lyapunov network, no value-function comparison, but it does sweep the training horizon n. `arxiv:2611.37732` ablates a regression to an undiscounted cost-to-go (not the RL value function) | **open, narrowed** (do not claim "multi-step helps" as new) |
| 1c | Probabilistic or Lipschitz-based certificate to replace "100% of N sampled states" | small | v4 reports only the percentage. Neighbouring work: Berkenkamp 2017 (GP, high probability), Chang & Gao sample-based ROA. No paper found that does this for generalized multi-step certificates. 2026-12-03: `arxiv:2612.00518` gives finite-sample violation bounds for a one-step certificate from expert data, and notes the simple bound from fresh test starts for a fixed controller | **narrowed**: a trajectory-level statement for a fixed certificate is a standard binomial bound; only a region-level or multi-step result could count |
| 2 | Study: how often does a sampled stability check pass for policies that fail a stricter check (SAC/PPO/TD-MPC on standard benchmarks)? | small | No study of this gap found. Neighbours: "Worrisome Properties of Neural Network Controllers" (arXiv 2307.15456), ARCH-COMP-style falsification | **open**, but value depends on the findings (an evaluation paper) |
| 3 | CBF safety filter for learned navigation in home-robot simulation | small to medium | **Crowded:** several learned-CBF navigation papers (e.g. `arxiv:2611.41794`, `openreview:refcXHU1Nh`), and a household-navigation safety benchmark (arXiv 2610.34674). A vacuum-specific benchmark was not found, but that is weak evidence | **low novelty unless the angle is narrowed**; park |
| 4 | Learned cleaning-robot coverage under partial observability, with a safety/stability check (my own suggestion of 2026-12-02) | medium | **Weak.** Learned coverage in unknown environments is already published: `pmlr:v235/jonnarth24a` (ICML 2024) and its sim-to-real follow-up (arXiv 2406.04920), RL coverage with cellular decomposition (2021), a Roomba simulation study (2022). A CBF-shielded coverage RL paper exists ("Constrained coverage of unknown environment using safe RL"), and SafeMac (arXiv 2210.06380). A Lyapunov-style stability certificate does not fit coverage (it is not a regulation problem). The one thing you know that papers don't (real home failure cases: cables, pet waste) is employer-side information | **dropped** as a first paper; kept only as a possible later application area |

**Four-question test.** 1a: falsifiable in sim yes; named gap yes (if my reading holds); not won by scale yes; your edge weak (theory), but it is computational. 1b/1c: yes/yes/yes; edge modest.
2: yes/partly/yes; edge: your engineering practice. 3: yes/no/yes/yes.

**Proposed plan (go/no-go gates).**
- Weeks 1-2: derive Thm 4.2 and the ε-δ step by hand (deep-read roadmap, steps 1-2); decide whether the Appendix A and E gaps are real. *Gate:* if both arguments are fine, drop 1a.
- Weeks 3-4: read MSACL (full text card) and the 5 closest cards; reproduce Fig. 1/Table 1 with their code. *Gate:* if MSACL already ablates the value function, drop 1b.
- Then choose **one headline question**, not a bundle. Current favourite: **1b** (does the RL value function matter in the nonlinear certificate?), because it is the cleanest to
  falsify. 1c and 2 are used only as extra analysis if they are cheap and support that one claim. Earlier (2026-12-02) I had proposed bundling 1b+1c+2; on reflection that
  spreads the effort over three contributions for a person with about 12 h/week, so the bundle is withdrawn.
- **Rule for combining ideas:** combine two things only if one result is needed to establish the other, and only if each piece alone is already worth a paper. Idea 4 failed both tests.
- Keep a parallel *learning* track on hardness/limits and non-asymptotic control (direction B in the transcript), but not as the first paper.

## Two separate tracks (opened 2026-12-03, at your request; not to be merged)
**Track A: control + robot learning.** Question 1b above (does the RL value function matter in the nonlinear certificate?). Has a base paper, a deep read and a first novelty check.
MSACL read in full on 2026-12-03: it does not answer 1b. Next: read `arxiv:2611.37732` closely, then reproduce the base paper's pendulum.

**Track B: computer vision.** *No question chosen yet.* Keyword counts from the corpus only (2026-12-03); **no novelty check**:
| Candidate area | Corpus signal | First doubt |
|---|---|---|
| B1: where pretrained depth models fail on transparent / reflective surfaces | surveyed 2026-12-03 (`research/surveys/track-b-transparent-reflective-depth-2024-26.md`): 69 papers kept, 4 read in full | **as phrased, largely done** (LayeredDepth, Booster/NTIRE) and method work is crowded; only narrower unchecked hypotheses remain (failure detection first); close to your employer's domain, so check your agreement |
| B2: test-time adaptation for depth | 2 matches (NeurIPS 2024, NeurIPS 2025) | small count may be a wording effect |
| B3: failure cases of Gaussian splatting | 11 matches (CVPR, NeurIPS, RSS and others) | active area with several fix-it methods already |
A thin-structure segmentation query found only 2 off-target matches.

**Time and gate.** About 8 h/week on A, 4 h/week on B, for 6 weeks (to about 2027-01-14).
- A passes if MSACL does not already answer 1b and the base paper's pendulum result reproduces on your GPU.
- B passes if one candidate survives a web novelty check **and** a public baseline reproduces on your GPU **and** you can show its failure in a plot.
- At the gate, pick one track for the paper; the other becomes reading only. Two full papers in 12 h/week is not realistic.

## Idea backlog (every research suggestion lands here; all are hypotheses)
Status: `unchecked` | `corpus` (corpus search only) | `narrowed` | `active` (see tables above) | `parked` | `dropped`.
Ideas that say the same thing share a row. Different ideas are not merged (rule for combining: above).

| # | Question | Source | Status | Next cheap test |
|---|---|---|---|---|
| I1 | Does the value function's advantage as certificate base shrink as horizon M grows? (sharpens 1b) | digest 12-03; MSACL note | corpus | one pendulum policy, 3 bases, M in {1,3,5,10} |
| I2 | How often does a certificate learned inside RL, or passing on samples, fail a stricter check? (part of direction 2) | digest 12-03; MSACL, Chang notes | corpus | pendulum: dense grid or solver check against sample count |
| I3 | Is the RL critic a better certificate base than a learned undiscounted cost or none? (1b in a small setting) | 2611.37732 note | corpus | SO(2) PPO policy; move to SE(3) if all cover everything |
| I4 | How much discounting can a value function take before it stops certifying stability? | Berkenkamp note | corpus; read Postoyan 2017 first | LQR in closed form, then pendulum |
| I5 | What is the smallest region near the goal that sampled or solver checks cannot certify, and what removes it? | Berkenkamp, Chang notes | corpus; web not searched, may be settled | 1-D linear system where the grid test fails for every resolution |
| I6 | When does a learned certificate beat plain simulation in cost or guarantee? | 2611.37732 note | unchecked | compare compute per hour with a sampled-trajectory bound |
| I7 | Can average-decrease Lyapunov conditions be certified from data with a sample bound? (related to 1c) | digest 12-02 | narrowed (see 1c) | follow 1c |
| I8 | Does the unstable-subspace sample-complexity result extend from LTI to a simple nonlinear class? | digest 12-02 | unchecked; likely hard | read `openreview:KwHsZJatB8` |
| I9 | Can lost gradient information through a CBF-QP safety filter be bounded? | digest 12-02 | unchecked | read `openreview:DDrGSEYxGU` |
| I10 | Do flow/diffusion planners keep their guarantee with an imperfect learned barrier function? | digest 12-02 | unchecked | read `openreview:refcXHU1Nh` |
| I11 | Can test-time world-model correction tell when it makes forecasts worse? | digest 12-03 | unchecked | read `arxiv:2612.00711` |
| I12 | Failure analysis of navigation / VLA models under home-robot conditions | landscape survey | unchecked; evaluation niche partly taken; employer check | novelty search |
| I13 | When does a small self-improvement loop drift or collapse? | landscape survey | unchecked | novelty search |
| I14 | What is provably hard about learning from demonstrations for coverage or navigation? | landscape survey | parked (learning track) | none yet |
| I15 | Efficient on-device perception on constrained robot hardware | landscape survey | unchecked; employer check | novelty search |
| I16 | How much of LayeredDepth's fine-tuning gain transfers to other backbones with cheap fine-tuning? (Track B, H1) | Track B survey | corpus; low surprise value | search citing work |
| I17 | Can a depth model's own disagreement flag its errors on glass? (Track B, H2) | Track B survey | corpus; web not searched | web search, then error-vs-disagreement plot |
| I18 | Does a depth error on glass change a navigation decision? (Track B, H3) | Track B survey | unchecked; employer check | search robotics venues |

## Direction log
- 2026-12-02: created. Candidate set 1a/1b/1c/2/3 from the control + robot-learning area map (`research/surveys/landscape-2025-26.md`) and the novelty checks above.
- 2026-12-02 (later): added direction 4 (cleaning-robot coverage) and dropped it after a novelty check (prior learned-coverage and CBF-shielded coverage work exist). Withdrew the 1b+1c+2 bundle in favour of one headline question (1b). Evidence: corpus search + 3 web searches, abstract level only; not exhaustive.
- 2026-12-03: opened two separate tracks (A = 1b; B = computer vision, scoping with candidates B1-B3, corpus keyword counts only). Gate about 2027-01-14.
- 2026-12-03 (later): Track B survey of B1. B1 as phrased marked largely done; narrower hypothesis "can a depth model's own disagreement flag its errors on glass?" noted, novelty not yet searched. B2 and B3 not surveyed. `interests.toml` keywords left unchanged until one B question is chosen.
- 2026-12-03 (daily digest): MSACL read in full; first half of the Track A gate passed (pendulum reproduction still to do). 1b narrowed (MSACL horizon sweep; `arxiv:2611.37732` cost-to-go ablation). 1c narrowed (`arxiv:2612.00518`). Possible sharpening of 1b, unchecked: vary the certificate horizon M as well as the base function.
- 2026-12-03 (reorganization): moved this content to `research/directions.md`; added the Idea backlog (I1-I18) from the digests, deep reads and surveys so far. No direction changed status.
