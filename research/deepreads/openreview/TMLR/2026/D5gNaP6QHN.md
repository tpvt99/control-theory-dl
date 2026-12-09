---
id: openreview:D5gNaP6QHN
title: "Attenuated Friction Sensitivity in Imagined Rollouts: A Kinematic-Consistency Diagnosis of a DreamerV3-Class Locomotion World Model"
venue: TMLR 2026 (rendered as "TMLR Beyond PDF"; the PDF header says "Not submitted yet")
pdf: raw-data/pdfs/openreview/TMLR/2026/D5gNaP6QHN.pdf
status: done
read: full text (24 pages incl. appendix; interactive figures read as static images)
date: 2026-12-08
---
# Attenuated Friction Sensitivity in Imagined Rollouts (Schäfer et al., TUM)

> **In short:** A DreamerV3 world model (DMC walker-walk) is swept over surface friction; real physics changes a constant-velocity residual (iKCE) with friction, free imagination does not (slope bounded |β| ≤ 0.12) · distrust the framing: the intended positive control failed, so "kinematic imagination" is only an interpretation; one task, one model family, a post-hoc equivalence margin · for us: an empirical warning that world-model rollouts may wash out physical-regime changes; relevant to world models as safety simulators (I11), not to Track A.

## Why this paper
Asks *what kind* of error a world model makes over long horizons, beyond "compounding error" (ref [6], MBPO). Proposes a test: does the imagined trajectory react when the physical regime (friction) changes? Touches Track B candidate B4 (world models with an evaluation angle) and I11; no guarantee or theory content.

## Formal setup
- System: DMC walker-walk (planar 9-DOF biped, MuJoCo), proprioceptive observations; DreamerV3 (NM512 PyTorch port), trained 1M steps; 5 checkpoints: seeds 0/1/2, a friction domain-randomized one (μ ~ U(0.1, 1.7)), and an actor trained with imagination horizon 64 (p.5, Table 2 p.19).
- Perturbation: all geom friction multiplied by μ at reset, 13 values in [0.1, 1.7]; "regime boundary" μ = 0.20 where reward falls below 50% of μ = 1 (p.5, Fig. 3, p.19).
- Metric (p.3): iKCE = (1/T) Σ_{t=0}^{T-1} ‖x̂_{t+1} − kin(x̂_t)‖², with x̂ = (z, ż) torso height and its velocity, kin = constant-velocity step, Δt = 25 ms (p.4, p.23). Also a 7-channel "gait" slice (p.22).
- Read-out: log-log slope β = ∂log iKCE / ∂log μ by least squares, 1000-sample percentile bootstrap over rollouts; "resolved" if the 95% CI excludes 0 (p.8). Imagination: 5 observed steps, then T = 16 or 64 imagined steps with the WM's own actor.
- Nothing is proven; it is a measurement paper.

## Main results (all empirical)
1. **H1, level (p.7-8, Table 1):** WM iKCE is ~180× physics at T = 16 and ~30× at T = 64. But the posterior encode-decode floor and one-step prior floor on *real* trajectories are at the same level (4-7×10⁻³); imagination is 0.55× the floor at T = 64. So the level mostly reflects the decoder, not accumulated imagination error (authors say so).
2. **H2, headline (p.9-10, Fig. 5, Table 3):** seed 0: β_phys = −0.220 [−0.301, −0.142], β_WM = −0.009 [−0.096, +0.082]; difference resolves in all three seeds. TOST equivalence at ±0.10 passes for seed 0, the gait view and DR K = 80, not for seeds 1-2.
3. **Decoder-controlled contrast (p.10-11, Table 4):** reconstruction and one-step-prior floors have resolved slopes (−0.213, −0.227) close to phase-matched physics (−0.285); free imagination through the same decoder −0.002. Mode and 16-sample-mean imagination also flat.
4. **Action-matched replay (p.10, Fig. 5c):** slope −0.075, about 4× shallower than physics, but the imagined walker sinks (median final height 0.19-0.42 vs 1.28-1.31 in free imagination; 74% of rollouts below 0.5).
5. **Horizon (p.12, Fig. 6):** physics slope emerges only by T = 64; WM slope ≈ 0 at T = 8...64.
6. **Long prefix (p.13, Fig. 7):** with 64 conditioning steps the slope is −0.127 but front-loaded; excluding the first 30 steps leaves −0.026 [−0.045, −0.006] (K = 80).
7. **Controls:** actor horizon 64 does not change the flatness (Fig. 8); DR checkpoint: difference unresolved at K = 20, resolved at K = 80 (p.14); open-loop replay collapses the walker at every μ, so a policy-free design is infeasible (p.15).
8. **Positive control failed (p.16-17):** joint-position noise before the encoder (pre-registered K = 80) gives no resolved WM slope, while physics responds weakly. Authors therefore scope the claim to "attenuated friction sensitivity of this residual", not "selectively kinematic" (p.17-18).

## Assumptions audit
| Assumption | Where used | Restrictive? | What breaks without it |
|---|---|---|---|
| A 1-D constant-velocity residual on (z, ż) carries the friction signal | whole H2 | yes | flat WM slope could mean the slice misses where the WM encodes friction; gait slice (same rollouts) is the only check |
| Linear log-log slope captures the response | p.5, p.8 | yes (authors note friction dissipation is peaked) | nonlinear responses read as zero |
| Free imagination with the WM's own actor is the right comparison | H2 | yes | imagined actor may simply recover the μ = 1 gait (Fig. 5c: imagined height returns to ~1.3), so "flat" may mean "imagination returns to the training regime" |
| 5 observations suffice to reveal the regime | H2 | yes | authors test 16-64 prefixes; still weak |
| ±0.10 equivalence margin | Table 3 | chosen post hoc (p.10) | equivalence claims weaken |

## Method in one pass
Train DreamerV3 → for each μ: run K rollouts in MuJoCo and K imagined rollouts (5-step prefix) → compute iKCE per rollout → regress log iKCE on log μ → bootstrap slope and physics-minus-WM difference. Key trick: compare the *slope* (response to a physical knob), not the level, and calibrate it with decoder floors on real data.

## Evidence audit
- One task, one model family, simulation only; 3 training seeds plus 2 variant checkpoints; K = 20 rollouts per cell (80 in reruns). Compute: ~24 h per checkpoint, ~2-3 h of sweeps on one RTX 5090 (p.18, p.22).
- Statistics are unusually careful (bootstrap differences, TOST, paired vs independent resampling, disclosed reruns and overlap of seeds in the K = 80 DR rerun, p.14). Headline seed 0 has the steepest physics slope of the three seeds.
- Pre-registration claims (joint-noise rerun, cross-seed sweep) are said to be timestamped in the repo (p.22); I did not check.
- The four "Evidence" observations (p.3) come from other systems (driving VLMs/VLAs, two by the same group, refs [9], [12]); motivation only.
- Code, checkpoints and CSVs: github.com/TUM-AVS/iKCE (p.22), not checked.
- An earlier workshop version (ref [13], RSS 2026 workshop) claimed "both channels respond" to joint noise; this version says that is not supported (p.17).

## Not verified / uncertain
- **Whether the flat slope reflects the transition model or only the actor-in-imagination drifting back to the trained gait.** The paper itself says transition-level sensitivity is unmeasured (p.17); Fig. 5c suggests free imagination recovers an upright posture at every μ.
- **Power on a noisy residual:** WM iKCE is ~30× physics and decoder-dominated; a slope of the physics size could be hidden by noise. The floor channels resolve slopes at similar levels, which argues against this, but I did not recompute anything.
- Equivalence margin chosen after the fact; bounds are per checkpoint, not simultaneous (p.10).
- Pre-registration timestamps, code and checkpoint availability: not checked.
- The "conjecture beyond the tested system" (p.1) has no evidence here.
- Interactive figures were read only as rendered snapshots.

## Extension ideas (hypotheses, unchecked)
1. **Idea:** test whether a world-model-based safety filter or certificate check, run in imagination, misses low-friction failures the real system shows.
   - **Why plausible:** attenuated regime sensitivity means imagined rollouts look safe where reality slips (Fig. 4 vs Fig. 5).
   - **Already done?** `paperhub search "world model counterfactual"` / "world model evaluation physical": WMEval `arxiv:2610.33894` does matched-action sim-vs-WM evaluation (abstract), `arxiv:2612.06735` uses WM rollouts as a safety-filter simulator (abstract); neither checked for a regime sweep.
   - **Cheapest test:** pendulum or cart-pole with a friction knob, small RSSM, compare violation rate of a fixed policy in sim vs imagination across μ.
2. **Idea:** low-dimensional analysis of when a latent model trained with dynamics randomization infers the regime from a short prefix.
   - **Why plausible:** the DR checkpoint is still flat (p.15); `arxiv:2610.32414` argues randomization can leave little predictive information for a context encoder (abstract).
   - **Already done?** partly, by 2610.32414 (abstract only).
   - **Cheapest test:** 1-D damped mass with random damping; measure identifiability of damping from k steps vs WM slope.
3. **Idea:** latent-space kinematic positive control (the authors' own open direction, p.18); not ours, low priority.

## Learning roadmap
1. DreamerV3/RSSM: posterior vs prior, imagination with the actor (ref [3]). Check: explain why encoder noise could be filtered before the transition.
2. MBPO-style compounding-error bound (ref [6]). Check: state which term grows with horizon.
3. Bootstrap CIs and TOST equivalence (general statistics knowledge). Check: why overlapping marginal CIs do not imply an unresolved difference (p.20).
4. Contextual world models: DALI (ref [7], `openreview:41bIzD5sit`), cRSSM (ref [8]).
**1-week plan (only if B4 is pursued):** day 1-2 read p.3-13 and Table 4; day 3 re-derive the iKCE of a trivial model and of physics for a 1-D slipping mass by hand; day 4-5 implement iKCE on a pendulum with a small learned model across a damping sweep; day 6-7 compare slopes with and without randomization.

## Teach-back questions
1. Why is a low iKCE *not* evidence of good dynamic imagination?
2. Why does the paper read slopes instead of levels, and what do the floor channels show?
3. What does the action-matched replay add, and why is its posture drift a problem?
4. What was the intended positive control, what happened, and how did it change the claim?
5. Why is open-loop replay infeasible for the walker?

## Related in the corpus
- `openreview:41bIzD5sit` DALI (ref [7]): contextual world model with counterfactual consistency on a context channel; the paper asks whether such models pass iKCE.
- `arxiv:2610.32414`: when dynamics randomization tests context inference; directly relevant to the flat DR result.
- `arxiv:2610.33894` WMEval: matched-action simulator vs world-model evaluation; same spirit, different metric.
- `pmlr:v306/chang26a`: questions compounding error as the main obstacle in MBRL search.
- `openreview:Je2QqXrcQq` R2-Dreamer (ref [14]): decoder-free Dreamer, where iKCE would need a probe.
- `arxiv:2612.06735`: world-model rollouts as a safety-filter simulator (abstract).

## Candidate research questions
- Does a world-model safety filter or sampled certificate, evaluated in imagination, underestimate violations after a physical-regime change (friction, payload)? (matches I11; related to I2)
- How many prefix steps does a randomization-trained latent model need to identify a dynamics parameter, compared with the information-theoretic minimum on a 1-D system? (new)
- Do VLA/WAM evaluation gaps hide regime insensitivity, i.e. do imagined or WAM rollouts respond to physical knobs at all? (matches I36/B4)
