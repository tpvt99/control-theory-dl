---
id: cvf:CVPR2026/Min_DepthFocus_Controllable_Depth_Estimation_for_See-Through_Scenes_CVPR_2026_paper
title: "DepthFocus: Controllable Depth Estimation for See-Through Scenes"
venue: CVPR 2026
date: 2026-12-03
status: short
read: full main text (supplementary not available in the file)
tags: [cv]
---
**Problem:** stereo depth in see-through scenes, choosing which of several overlapping surfaces to return.
**Setting:** calibrated stereo, supervised.
**Method:** a scalar condition c in [0,1] (reference disparity) steers a ViT stereo network built on S²M², through a conditional mixture-of-experts and condition injection in the fusion and refinement stages; auxiliary transparent/reflective segmentation loss.
**Guarantee:** none (the "properties" of an ideal conditional estimator are design targets, not proven).
**Evidence:** trained on 2M public stereo pairs plus about 500k synthetic multi-layer pairs. Booster reflective/transparent Bad-4: FoundationStereo 53.37, fine-tuned S²M² 25.52, DepthFocus 14.70 (Table 1, p.12601). Own lab bilayer set (5 scenes, acrylic plates, 180 pairs): three single-layer baselines about 99-100 Bad-4 on the plate surface, DepthFocus 7.33-8.72 (Table 3). LayeredFlow layer-1 Bad-3: fine-tuned S²M² 23.10, DepthFocus 13.95 (Table 4). Ablation Table 5.
**Limitations / future work (authors' words):** no limitations section; accuracy is lower on intermediate layers (p.12601-12602).
**Not verified:** baseline fine-tuning fairness, seeds (not stated), training compute (not stated in main text), supplementary claims on real-world generalization of the segmentation loss.
**Why it might matter to the owner:** the strongest B1 competitor; training scale (millions of pairs) is far beyond one RTX 5000, so competing on accuracy is not realistic.
