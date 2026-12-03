# Track B survey: depth and 3D on transparent / reflective surfaces, 2024-2026

Written 2026-12-03. Scope is candidate **B1** only, not all of computer vision and not B2 or B3.

## What was covered
- Filter on titles and abstracts, year >= 2024: a surface word (transparent, reflective, specular, glass, mirror, non-Lambertian, translucent, refractive)
  and a task word (depth, stereo, reconstruction, Gaussian splatting, point cloud, segmentation, pose, NeRF, grasping, navigation): **227 matches**.
- **81 strong** matches (surface word in the title or twice in the abstract): 38 from 2025, 32 from 2026, 11 from 2024.
- After removing off-topic ones and adding a few possible misses: **69 papers**, in two groups of 25 and 44.
- Read: abstracts of the 25 (truncated at about 1,150 characters), first 330 characters of the 44, **full text of 4** (cards in `research/deepreads/`).
- Gaps: NeurIPS 2024 abstracts are about 25% complete (1,113 of 4,493; crawl running). Nothing before 2024. ICRA, IROS and RA-L are not in the corpus,
  which matters here because much transparent-object robotics appears there. Keyword matching misses papers with other wording.

## Group 1: depth, pose, segmentation, grasping (25)
By edition: ICCV 2025 5, ICML 2026 3, CVPR 2025 2, CVPR 2026 2, ECCV 2024 2, CoRL 2024 2, CoRL 2025 2, ICLR 2026 2, WACV 2026 2, ICLR 2025 1, NeurIPS 2025 1, arXiv 2026 1.
Themes (a paper is listed once):

| Theme | n | Papers |
|---|---|---|
| Multi-layer depth: benchmark and methods | 4 | LayeredDepth `cvf:ICCV2025/Wen_Seeing_and_Seeing_Through_the_Glass_Real_and_Synthetic_Data_ICCV_2025_paper`, SeeGroup (CVPR 2026), DepthFocus (CVPR 2026), LayeredFlow `ecva:eccv_2024/289` (optical flow) |
| Better single-surface depth or normals on these materials | 5 | D3RoMa `pmlr:v270/wei25c`, GHOST `pmlr:v306/zhao26m`, PolarDepth `pmlr:v306/dong26i`, TransNormal `pmlr:v306/li26ao`, reflective self-supervised depth `openreview:XdRIno98gG` |
| General stereo / multi-view models that also target ill-posed surfaces | 5 | Stereo Anywhere (CVPR 2025), BridgeDepth (ICCV 2025), monocular-prior fusion stereo (ICCV 2025), MonoMVSNet (ICCV 2025), DispViT `openreview:c21yqwf02V` |
| Pose, segmentation, reconstruction of objects | 5 | `ecva:eccv_2024/5039`, SingRef6D `openreview:t4irkwEXhr`, KMOPS (WACV 2026), TransCues segmentation (WACV 2026), sparse-view transparent depth with 2DGS (ICCV 2025) |
| Robot use | 5 | Camera Depth Models `openreview:sWyX1BpeN4`, T2SQNet `pmlr:v270/kim25d`, FetchBot `pmlr:v305/liu25c`, RoboChemist `pmlr:v305/zhang25i`, `arxiv:2610.35626` |
| Mostly passing mention | 1 | DORNet depth super-resolution (CVPR 2025) |

Several entries outside the first two themes (MonoMVSNet, monocular-prior fusion, DispViT, Camera Depth Models, RoboChemist, `arxiv:2610.35626`) mention these surfaces in only one abstract sentence.

## Group 2: reconstruction, rendering, other (44)
CVPR 2026 11, CVPR 2025 11, ICCV 2025 6, ECCV 2024 4, WACV 2026 3, ICLR 2026 2, ICLR 2025 2, NeurIPS 2024 2, NeurIPS 2025 2, ICML 2026 1.
From truncated abstracts only: mostly Gaussian-splatting and neural-surface methods for reflective, specular or transparent scenes, a visible cluster using polarization,
and new data (3DReflecNet, ICTPolarReal, Digital Twin Catalog). A few are off the question (radar pose, car dataset, HDR lighting). I did not count sub-themes.

## The four full texts

| Paper | Claim | Evidence I read | Weak point |
|---|---|---|---|
| LayeredDepth | SOTA depth models struggle on transparent objects | first-layer quadruplet accuracy 52-71% for existing methods, 75.20% after fine-tuning Metric3D V2 on synthetic data | only one backbone fine-tuned |
| DepthFocus | steerable stereo handles layered scenes | Booster reflective/transparent Bad-4 14.70 vs 25.52 (fine-tuned S²M²) and 53.37 (FoundationStereo) | trained on about 2.5M stereo pairs; no limitations section |
| D3RoMa | diffusion stereo helps manipulation | tabletop grasp success 0.77 vs 0.50 (ASGrasp), 0.45 (raw) | 670 ms per frame; trial count not found |
| GHOST | repainting glass as opaque helps frozen models | MoGe2 REL 0.025 to 0.013 on ClearGrasp, ground-truth masks used for scoring | no limitations stated; one ablation row looks inconsistent |

SeeGroup (abstract only) reports LayeredDepth quadruplet accuracy 61.34% to 70.09% for multi-layer depth. That is a different protocol from the 75.20% single-layer number; do not compare them.

## Outside the corpus (web search; summaries only, pages not read in full)
- Booster is an established benchmark for specular and transparent depth, with a monocular split, and there are NTIRE challenges on it (2023, 2024, 2025).
- The 2025 challenge report search summary says models still struggle on mirrors and water.
- Also found: a TRICKY workshop at ECCV 2024 and a 2025 study comparing depth models on industrial objects.
- I found no dedicated 2025-26 foundation-model failure-analysis benchmark. Two searches is weak evidence.

## Verdict on B1 (a judgment, not a result)
**"Measure where pretrained depth models fail on glass and mirrors" is largely done.** LayeredDepth evaluates many current models on 1,500 real images, and Booster plus
the NTIRE challenges cover the same question on another dataset. **"Build a more accurate method" is crowded** and the strongest entry trains at a scale one 16 GB GPU will not match.
So B1 as phrased in the directions table should not be the Track B question.

Narrower questions that this reading did not find answered. All are **hypotheses, unchecked**, and are alternatives, not parts of one project:

| | Question | Why it is not obviously done | What would kill it |
|---|---|---|---|
| H1 | How much of the LayeredDepth fine-tuning gain transfers to other backbones, using only cheap adapter-style fine-tuning? | LayeredDepth fine-tuned only Metric3D V2 | a citing paper or the supplement already reports it; gain is mostly a data effect nobody doubts. Low surprise value |
| H2 | On pixels where a model is wrong on glass, can its own uncertainty or test-time disagreement tell you? | none of the four full texts evaluates failure *detection* (D3RoMa only visualizes sample variance, App. D) | existing uncertainty-on-non-Lambertian work (not searched yet) |
| H3 | Does a depth error on glass matter for a navigation decision (hit or miss), and which metric predicts that? | none of the four evaluates navigation | prior work in ICRA/IROS, which the corpus does not hold; very close to your employer's domain |

## Five-question test (answer before spending more than a weekend)
1. Can you name the failure and the plot that shows it?
2. Does a public baseline reproduce in a week on the RTX 5000?
3. Does one experiment run in under a day?
4. Do you learn something if the gain is zero?
5. Have you read the three closest papers?

Today H1 and H2 plausibly pass 2 and 3 (not tested). None passes 5. H1 is weak on 4.

## Suggested next step
Search novelty for H2 first (web and corpus), then run Depth Anything V2 on the public LayeredDepth validation images and make the error-versus-disagreement plot.
If that search finds the work, drop B1 and survey B2 or B3 instead.

**Employer note:** B1, and H3 especially, is close to home-robot perception. Check your employment agreement, and use only public data and no internal know-how.

## Not verified
No result was reproduced. Baseline fairness, supplementary material (LayeredDepth, DepthFocus) and annotation quality were not checked. 65 of the 69 papers were not read in full.

## Sources (web)
- Booster: https://arxiv.org/pdf/2301.08245
- NTIRE 2025 challenge report: https://arxiv.org/pdf/2506.05815
- NTIRE 2024 challenge report: https://openaccess.thecvf.com/content/CVPR2024W/NTIRE/papers/Ramirez_NTIRE_2024_Challenge_on_HR_Depth_from_Images_of_Specular_CVPRW_2024_paper.pdf
- TRICKY 2024 workshop: https://cris.unibo.it/retrieve/d4cce1c7-f86a-436a-88a2-3c5e84356a05/tricky2024_camera-ready.pdf
- Industrial-objects study (ISPRS 2025): https://isprs-archives.copernicus.org/articles/XLVIII-1-W6-2025/175/2025/isprs-archives-XLVIII-1-W6-2025-175-2025.pdf
- LayeredDepth (arXiv): https://arxiv.org/html/2503.11633v1
