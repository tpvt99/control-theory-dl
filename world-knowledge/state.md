# What the world is doing (rolling summary)

Updated: 2026-12-03. **Cap: 80 lines.** Rewrite and prune; don't append forever. History lives in `world-knowledge/daily/`.
Evidence tags: [counts] keyword counts, [abs] abstracts or titles, [full] full text read (some notes cover the main body only).
Coverage: only papers in our corpus, mostly ranked by `interests.toml`. arXiv API worked again on 2026-12-03. No ICRA/IROS/RA-L.

## Big picture
- LLM agents and reasoning with RL grew fast from 2025 to 2026 (ICLR agents 1.4→4.3%, reasoning 1.2→6.9%) [counts] `research/surveys/landscape-2025-26.md`
- Robot learning is concentrated at CoRL and RSS; 2-3% at ICLR/ICML/NeurIPS [counts]
- 3D vision (12-16% of CVPR) and efficient/on-device work (7-9%) are steady; self-improvement is about 1% everywhere [counts]
- New benchmarks are growing; a benchmark alone is weak differentiation [counts]

## Control + learning (Track A area)
- Base paper: multi-step *average* Lyapunov decrease on top of the RL value function, `openreview:N67DlqK5C4`; certifies by sampling, two possible proof gaps (unconfirmed) [full] `research/deepreads/openreview/NeurIPS/2025/N67DlqK5C4.md`
- MSACL (arXiv 2512.24955): n-step Lyapunov loss inside SAC; separate certificate network, only plotted; best-of-5-runs results table [full] `research/deepreads/arxiv/arXiv/2025/2512.24955.md`
- Certificates for fixed learned controllers are active: `arxiv:2611.37732` (region of attraction from undiscounted cost, Lie groups) [full], `arxiv:2612.00518` (finite-sample violation bounds from expert data) [full], `arxiv:2611.41718` (M-step constraint) [full, partial]
- Reach-avoid value functions for safety: `arxiv:2612.03432`, `arxiv:2612.00249` [abs]
- Safe RL is a large cluster, mostly empirical; flow/diffusion planners with barrier functions, e.g. `openreview:refcXHU1Nh` [abs]
- Safety filter inside policy vs environment: `openreview:DDrGSEYxGU` [abs]
- Finite-sample learning to control (LTI/LQR): `openreview:KwHsZJatB8`, `pmlr:v286/zhang25b`, `openreview:VD4PFpecG2` [abs]

- Foundations behind Track A (Semantic Scholar counts 2026-12-03, from the references of the base paper, MSACL, 2611.37732; not read): Berkenkamp 2017 arXiv 1705.08551 (1095), Dawson survey arXiv 2202.11762 (501), Chang Neural Lyapunov Control arXiv 2005.00611 (454), Richards arXiv 1808.00924 (304), Postoyan 2017 discounted-cost stability (114)

- Deep reads 2026-12-03: Berkenkamp 2017 `research/deepreads/arxiv/arXiv/2017/1705.08551.md`, Chang 2019 `research/deepreads/arxiv/arXiv/2020/2005.00611.md` [full]; `arxiv:2611.37732` [full, partial]
- Repeating weak spot (my reading): sampled or solver checks near the goal need an excluded ball or extra local argument (1705.08551, 2005.00611, 2611.37732)

## World models
- Test-time correction of pretrained world models: `arxiv:2612.00711`, `arxiv:2612.03543` [abs]

## Vision: transparent / reflective surfaces (surveyed 2026-12-03)
- Failure measurement largely done (LayeredDepth) [full]; accuracy race crowded and large-scale (DepthFocus) [full]
- Reconstruction side dominated by Gaussian splatting and neural surfaces [abs] `research/surveys/track-b-transparent-reflective-depth-2024-26.md`

## Open threads (hypotheses, unchecked)
- 1b (open, narrowed): does the RL value function matter in the nonlinear certificate? Possible sharpening: does its advantage shrink as horizon M grows?
- 1c narrowed by 2612.00518. 1a unchanged. (`research/directions.md`, Current directions)
- How often do certificates learned inside RL violate their own condition?
- Track B: topic undecided (vision, small world models, or LLM agents)

## Next
- Owner studies: Berkenkamp note (check its two points by hand), then Chang, then 2611.37732.
- Then reproduce the base paper's pendulum on the RTX 5000 (second half of the gate, about 2027-01-14).
