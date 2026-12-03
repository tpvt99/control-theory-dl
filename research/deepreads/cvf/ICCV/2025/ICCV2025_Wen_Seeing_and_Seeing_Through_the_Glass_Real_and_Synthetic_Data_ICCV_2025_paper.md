---
id: cvf:ICCV2025/Wen_Seeing_and_Seeing_Through_the_Glass_Real_and_Synthetic_Data_ICCV_2025_paper
title: "Seeing and Seeing Through the Glass: Real and Synthetic Data for Multi-Layer Depth Estimation"
venue: ICCV 2025
date: 2026-12-03
status: short
read: full text (reference list skimmed)
tags: [cv]
---
**Problem:** depth of every visible surface on and behind transparent objects from one RGB image (multi-layer depth).
**Setting:** monocular, supervised; real benchmark with human relative-depth labels, procedural synthetic training data.
**Method:** LayeredDepth (1,500 real images, 14.2M relative-depth tuples) plus a modified Infinigen Indoors generator (15,300 images); three baselines on a NeWCRFs backbone (multi-head, layer-index concatenation, recurrent).
**Guarantee:** none.
**Evidence:** first-layer quadruplet accuracy (Table 2, p.6720): Metric3D V2 55.14%, Depth Anything V2 70.43%, Depth Pro 69.46%, Depth4ToM 70.61%, Metric3D V2 fine-tuned on their synthetic data 75.20%. Pairwise: Depth Pro 87.39%, fine-tuned Metric3D 89.53%. Synthetic zero-shot errors are higher on transparent pixels (Table 3, p.6721).
**Limitations / future work (authors' words):** baselines are "proof-of-concept" with "significant room for improvement", artifacts at object boundaries (p.6720). No limitations section.
**Not verified:** multi-layer baseline numbers (Table 1) did not convert reliably to text; annotation accuracy not stated; supplementary not read. Only Metric3D V2 was fine-tuned (reason given: public fine-tuning code), so gains for Depth Anything V2 or Depth Pro are not shown.
**Why it might matter to the owner:** the public benchmark for Track B candidate B1; the broad "where do depth models fail on glass" measurement is already done here.
