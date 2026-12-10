# Bilevel optimization: where it stands (2026-12-07)

Asked by the owner (past bilevel project with a professor; theory did not get done). Evidence: `paperhub search` keyword counts (title +
abstract match on "bilevel"), 4 web searches (snippets only, papers not read), and the deep read of PARL (`arxiv:2308.02585`).
Keyword matching undercounts papers that say "Stackelberg" or "hypergradient" (62 and 35 corpus matches) instead.

## Share of main-track papers matching "bilevel" [counts]
| Series | 2024 | 2025 | 2026 |
|---|---|---|---|
| ICML | 17 / 2610 = 0.65% | 13 / 3330 = 0.39% | 23 / 6552 = 0.35% |
| NeurIPS | 23 / 4493 = 0.51% | 26 / 5286 = 0.49% | not in corpus |
| ICLR | not in corpus | 13 / 3703 = 0.35% | 13 / 5351 = 0.24% |
| L4DC + RSS + CoRL | 1 | 3 | 1 |
Steady in raw count, flat to falling as a share. Almost absent from robotics/control venues.

## Clusters (titles from the corpus; not read)
- **Generic algorithms and rates (crowded, strong groups):** Hessian/Jacobian-free nonconvex-PL bilevel (ICML 2024), generalized smooth
  bilevel with nonconvex lower level (ICML 2025), single-loop under flatness (NeurIPS 2025), heavy-tailed noise (JMLR 2026), global
  optimality conditions (ICLR 2025, web), tuning-free and decentralized methods (ICLR 2025, web).
- **Bilevel RL / RLHF theory:** PARL (ICLR 2024), penalty-based bilevel RL and RLHF (ICML 2024, JMLR 2025), hypergradient without lower-level
  convexity (AISTATS 2025), sample complexity of bilevel RL (NeurIPS 2025), Hessian-free bilevel actor-critic for LLM fine-tuning
  (AISTATS 2026, arXiv 2601.16399). Web: iterative RLHF framed as bilevel/Stackelberg in several 2024-26 papers.
- **LLM applications (mostly empirical):** data reweighting (ScaleBiO, ACL 2025), safety data selection (SEAL, ICLR 2025), pretraining data
  selection (BLISS, ICML 2026), LoRA-MoE allocation, ZO fine-tuning. Compute-heavy.
- **Robotics:** 3 corpus matches for "bilevel optimization robot" (bilevel DPO for hierarchical RL, ICLR 2026; differentiable TAMP, RSS 2025).
  Web: bilevel gait generation for real-time control (arXiv 2409.12366), joint differentiable optimization + certificate verification as a
  bilevel problem (arXiv 2201.12243). Closed-loop guarantees: none found.

## I37 (cost design so the RL value function is a Lyapunov function), web check
- Known core: an exact optimal value function with a cost positive away from the goal decreases along trajectories (classical; web snippet);
  inverse optimality: every control Lyapunov function is the value of some cost (arXiv 2104.04483).
- The Dawson survey (arXiv 2202.11762) is reported (snippet) to say constructing such rewards in general is "not well understood".
- The base paper (arXiv 2505.10947) lists using generalized Lyapunov conditions to guide reward design as future work (snippet).
- Closest bilevel work: arXiv 2201.12243 (upper: controller and model, lower: certificate search), reward given.
- Verdict: the exact-value case is known; what is open is the discounted, approximate case, which is I4. I37 narrowed accordingly.

## Hypotheses (unchecked)
- Theory is tractable when the lower level has structure (LQR, convex QP/MPC): unique solution, closed-form sensitivity. Backlog I38.
