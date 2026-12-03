---
id: pmlr:v306/zhao26m
title: "GHOST: Geometry-Guided Hallucination of Opaque Surface Textures"
venue: ICML 2026
date: 2026-12-03
status: short
read: full text, including appendix; Tables 5-6 checked on the PDF page
tags: [cv]
---
**Problem:** off-the-shelf depth and 3D reconstruction models fail on transparent objects.
**Setting:** image preprocessing; downstream models unchanged; supervised modules.
**Method:** four networks in sequence (segmentation, alpha/foreground decomposition, surface normals, texture synthesis, using DINOv3 features) repaint transparent regions as opaque.
**Guarantee:** none.
**Evidence:** modules trained on ClearGrasp/ClearPose (segmentation also Trans10K-v2); depth on ClearGrasp, error on masked pixels using ground-truth masks. REL: DA3 0.031 to 0.023, MoGe2 0.025 to 0.013 (Table 2, p.5). Zero-shot on TROS (Table 7). Specialist SwinDRNet (REL 0.014) beats four of the five GHOST combinations (Table 3, p.6). Partial pipelines are mostly worse than raw input (Tables 5-6, p.7). 0.38 s per view on a 4090. Seeds not stated.
**Limitations / future work (authors' words):** not stated.
**Not verified:** which ClearGrasp split (real or synthetic) is used for depth is unclear; Table 5 row "TDINO+TDecomp+GSTNet" has REL 0.356 beside MAE 0.039, which looks inconsistent with the other rows (possible typo). The abstract's "significantly enhances" holds for the tables, but gains are small for some models (VGGT RMSE 0.021 to 0.020).
**Why it might matter to the owner:** a "plug-in before a frozen model" design is already published at ICML.
