# What the world is doing (rolling summary)

Updated: 2026-12-09. **Cap: 80 lines.** Rewrite and prune; don't append forever. History lives in `world-knowledge/daily/`.
Evidence tags: [counts] keyword counts, [abs] abstracts or titles, [full] full text read (some notes cover the main body only).
Coverage: only papers in our corpus, mostly ranked by `interests.toml`. arXiv API worked 2026-12-03 to 12-09 (submissions through 12-08 in; 12-09 not yet served). ICRA/IROS/RA-L/T-RO/CDC/ACC/TAC/Automatica 2024-26 via OpenAlex since 12-08 (CDC/ACC 2026 not yet indexed).

## Big picture
- LLM agents and reasoning with RL grew fast from 2025 to 2026 (ICLR agents 1.4→4.3%, reasoning 1.2→6.9%) [counts] `research/surveys/landscape-2025-26.md`
- Robot learning is concentrated at CoRL and RSS; 2-3% at ICLR/ICML/NeurIPS [counts]
- 3D vision (12-16% of CVPR) and efficient/on-device work (7-9%) are steady; self-improvement is about 1% everywhere [counts]
- New benchmarks are growing; a benchmark alone is weak differentiation [counts]
- Repeating weakness in robot-learning papers: about two thirds of the 30 deep-read 12-07 state no seeds or use one run; 12-08: 2 of 6 VLA/WAM reads report seed spread (`arxiv:2612.07033`, `arxiv:2612.07734`); gaps often within noise (readers' estimates) [full]
- **Repeating (12-07 to 12-09): "guarantees" weaker than claimed**: coverage not safety `arxiv:2612.07204`; unchecked invariance `arxiv:2612.07925`; sampling instants only `arxiv:2612.07311`; continuous-time only while the implementation is sampled (`arxiv:2612.13203`, `arxiv:2612.13380`); planned chunk only (`arxiv:2612.12245`) (07204, 07311 checked by me) [full]
- **Repeating (12-07, 12-09): error bounds assumed, never estimated**: 5 of 19 readers on 12-09 (`arxiv:2612.12642` ✔, `arxiv:2612.09522`, `arxiv:2612.08450` bound fails on 575/640 updates, 12245, 13380). Estimating them for CBF filters is already a conformal line (`arxiv:2503.17395`, `arxiv:2407.03569`) [full, abs]
- VLA efficiency and adaptive reasoning (when to think or call the large model) is a steady daily theme: 35 VLA mentions on 12-07, e.g. `arxiv:2612.05733`, `arxiv:2612.06901`; small VLA on consumer GPU `arxiv:2612.05650` [counts, abs]

## Control + learning (Track A area)
- Base paper: multi-step *average* Lyapunov decrease on top of the RL value function, `openreview:N67DlqK5C4`; certifies by sampling, two possible proof gaps (unconfirmed) [full] `research/deepreads/openreview/NeurIPS/2025/N67DlqK5C4.md`; 13 citing papers in OpenAlex (12-08), none does 1b by abstract, 2 Elsevier ones unread [abs]; daily watch: `paperhub cites`
- MSACL (arXiv 2512.24955): n-step Lyapunov loss inside SAC; separate certificate network, only plotted; best-of-5-runs results table [full] `research/deepreads/arxiv/arXiv/2025/2512.24955.md`
- Certificates for fixed learned controllers are active: `arxiv:2611.37732` (region of attraction from undiscounted cost, Lie groups) [full], `arxiv:2612.00518` (finite-sample violation bounds from expert data) [full], `arxiv:2611.41718` (M-step constraint) [full, partial]
- Reach-avoid value functions for safety: `arxiv:2612.03432`, `arxiv:2612.00249` [abs]
- Safe RL is a large cluster, mostly empirical; flow/diffusion planners with barrier functions, e.g. `openreview:refcXHU1Nh` [abs]
- Safety filter inside policy vs environment: `openreview:DDrGSEYxGU` [abs]; predictive safety filter for any learned policy, communication-free multi-agent, exact-model guarantee `arxiv:2612.07311` [full]
- Cost critics as gates, measured: S2B-STAR 18% false-safe rate on executed boundary actions `arxiv:2612.12642` (checked); reach-avoid value used as objective only `arxiv:2612.08611` [full]
- **Repeating (12-04, 12-07): value functions or critics used as safety certificates.** Barrier critic with Bellman target `arxiv:2612.04327`; RL barrier-*value* function, finite horizon, frozen at a residual-chosen time, padding from an assumed error bound `arxiv:2612.06244`; VLA noise-space barrier filter `arxiv:2612.03665`; almost-sure safe offline RL `arxiv:2612.04716`; feasible-set PPO `arxiv:2612.05478` [full]. Deep read of 2612.06244 [full]: its padding bound assumes a smooth barrier and the experiments exceed its own slack limit
- Complete verification is getting cheaper: distributed αβ-CROWN about 30x faster on Lyapunov neural controllers (32 B200s) `arxiv:2612.06067` [abs]; sound neural-ODE reachability toolbox TNODEV `openreview:3lbdS0A1N5` (assumes exact ode45) [full]
- Risk-constrained RL as a CMDP via a worst-violation state `arxiv:2612.07728` [full]; stochastic VI flows reach only a c²/(2η) ball under persistent noise `arxiv:2612.07633` [full]
- Theory: polynomial Lyapunov degree can be exponential in Lipschitz/decay ratio (claimed), `arxiv:2612.03890` [abs]
- Bilevel optimization: 0.2-0.7% of ICML/NeurIPS/ICLR 2024-26, flat or falling; generic rates crowded; rare at robotics venues [counts] `research/surveys/bilevel-2024-26.md`
- Finite-sample learning to control (LTI/LQR): `openreview:KwHsZJatB8`, `pmlr:v286/zhang25b`, `openreview:VD4PFpecG2` [abs]

- Foundations behind Track A (Semantic Scholar counts 2026-12-03, from the references of the base paper, MSACL, 2611.37732; not read): Berkenkamp 2017 arXiv 1705.08551 (1095), Dawson survey arXiv 2202.11762 (501), Chang Neural Lyapunov Control arXiv 2005.00611 (454), Richards arXiv 1808.00924 (304), Postoyan 2017 discounted-cost stability (114)

- Deep reads 2026-12-03: Berkenkamp 2017 `research/deepreads/arxiv/arXiv/2017/1705.08551.md`, Chang 2019 `research/deepreads/arxiv/arXiv/2020/2005.00611.md` [full]; `arxiv:2611.37732` [full, partial]
- Repeating weak spot (my reading): sampled or solver checks near the goal need an excluded ball or extra local argument (1705.08551, 2005.00611, 2611.37732)
- **Our experiment I4 (closed 12-09, `experiments/I4-discount-lqr/`):** with exact LQR values, discounting breaks the one-step value certificate in 2+ dimensions (double integrator; 100% of 100 random 3-D systems, median gap 0.33 in γ) but not on the pendulum linearization (a weak 1b testbed); M ≈ 51 at the threshold. Known side: `arxiv:2403.19007` (CDC 2024, read in full) proves exact discounted PI stabilizing with Lyapunov V + W/γ (one-step). Open for 1b: multi-step decrease of V alone with a learned critic

## World models
- Test-time correction of pretrained world models: `arxiv:2612.00711`, `arxiv:2612.03543` [abs]
- Planners exploiting hierarchy/composition errors: `arxiv:2612.04158`, `arxiv:2612.03945` [abs]
- World-model rollouts as a safety-filter simulator `arxiv:2612.06735` [abs]
- Full-text findings 12-07 (readers' reports): LoRA > full fine-tuning for memory VLAs `arxiv:2612.06133`; recovery fine-tuning on own states helps WAM driving `arxiv:2612.05381`; CoT helps driving VLAs only when acting `arxiv:2612.06901` [full]
- World-action models (video + action) rising: 18 mentions on 12-07, 6 papers on 12-08, e.g. `arxiv:2612.05971`, `arxiv:2612.05187`; frozen encoder + regression head matches WAMs at 5x speed (`arxiv:2612.07966`, no seeds) [counts, full]
- Conformal shields around VLAs/WAMs exist: CS-WAM `arxiv:2612.07204` (long-run coverage bound only), ACoFi `pmlr:v331/huriot26a`, OCS `arxiv:2612.10763` (finite-N run-level bound, vacuous at robot budgets; checked) [full, abs]
- Filters around frozen VLAs/WAMs and their gap to execution: CRISP `arxiv:2612.13380`, denoising-time CBF `arxiv:2612.12245`, Embodied Veto `arxiv:2612.12911`; frozen-VLA correction layers `arxiv:2612.08624`, `arxiv:2612.09961` (no bounds) [full]
- VLA evaluation: preregistered paired SO101 study `arxiv:2612.12567`; frozen representation encoders beat generator latents for WAMs (`arxiv:2612.12528`, one seed); 25 VLA safety benchmarks already (`arxiv:2612.10080`) [full]
- World-model failure diagnosis, a new small cluster: imagination ignores friction `openreview:D5gNaP6QHN`; detect vs locate failures `arxiv:2612.07580` [full]

## Vision: transparent / reflective surfaces (surveyed 2026-12-03)
- Failure measurement largely done (LayeredDepth) [full]; accuracy race crowded and large-scale (DepthFocus) [full]
- Reconstruction side dominated by Gaussian splatting and neural surfaces [abs] `research/surveys/track-b-transparent-reflective-depth-2024-26.md`
- Neighbours: depth uncertainty in locomotion `arxiv:2612.04822`; test-time adaptation of depth/pose `arxiv:2612.03732` [abs]

## Open threads (hypotheses, unchecked)
- 1b (open, narrowed): does the RL value function matter in the nonlinear certificate? Possible sharpening: does its advantage shrink as horizon M grows?
- 1c narrowed by 2612.00518. 1a unchanged. (`research/directions.md`, Current directions)
- How often do certificates learned inside RL violate their own condition? (I2; 2612.06244 reports its residual holds on 97% of samples; 3 readers re-proposed it on 12-08; TNODEV gives a sound side)
- I23 (failure warning from the policy's own signals) likely crowded: FIPER `openreview:BXJWKpEfro`, Sentinel `pmlr:v270/agia25a`, P^2 `arxiv:2610.31613`, CASC `arxiv:2612.04466` [abs], TRACE `arxiv:2612.06941` [full]; open angle: clock-only baseline (I41)
- New near Track A (12-07): I27 gauge map onto a Lyapunov-decrease action set, I28 masked decrease penalty, I34 bounded residual on frozen base
- I25 (12-07): finite-horizon undiscounted value as Lyapunov candidate, after `arxiv:2612.06244`; I26 (estimate its error bound from data) crowded in general on 12-09, only the RL-value padding case may be open
- Track B: topic undecided; candidates B1-B3 (vision) and **B4 VLA / world-action models with a guarantee or evaluation angle** (I36). Open parts as of 12-09: a per-episode shield bound (I40; OCS gives only run-level) and the planned-vs-executed chunk gap (I42, new)
- New 12-08: I39 CVaR on a certificate's decrease residual (Track A); merges I37→I4, I7→1c, I22→I23

## Next
- Owner follows a 1 h/day plan from 2026-12-04 on the base paper (`research/study-roadmap.md`); other deep reads wait.
- Then reproduce the base paper's pendulum on the RTX 5000 (second half of the gate, about 2027-01-14).
