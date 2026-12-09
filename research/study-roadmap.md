# Study roadmap: optimization, ML, control, RL (written 2026-12-03)

Assumes about 12 h/week, split **6 h study + 6 h research**. Hour budgets and ordering are Claude's estimates.
Links were found by web search on 2026-12-03; course contents were not read. "(link unconfirmed)" means check it yourself.

## One spine, not five subjects
math -> control (Lyapunov) -> optimization -> dynamic programming / RL -> learning theory.
Deep learning and general AI are looked up when a project needs them.

## Phases
| Phase | When | Main source | Also | Done when you can |
|---|---|---|---|---|
| 0. Math repair | Dec 2026 - Jan 2027 (~40 h) | Deisenroth, Faisal, Ong, [Mathematics for Machine Learning](https://www.cambridge.org/academic/subjects/computer-science/pattern-recognition-and-machine-learning/mathematics-machine-learning?format=PB), Part I (free PDF from the authors' site, link unconfirmed) | [MIT 18.06](https://ocw.mit.edu/collections/most-popular-courses) and [MIT 18.05](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/) for extra problems on weak topics; short proof-writing / real analysis practice | explain eigenvalues, SVD, positive definite matrices, gradients, conditional expectation; write an epsilon-delta proof |
| 1. Control and stability | Jan - Mar 2027 (~75 h) | [Tedrake, Underactuated Robotics](https://underactuated.mit.edu/) (pendulum, [Lyapunov](https://underactuated.csail.mit.edu/lyapunov.html)) | Astrom & Murray, [Feedback Systems](https://www.cds.caltech.edu/~murray/amwiki/Second_Edition.html) (second edition moved to fbsbook.org, free text unconfirmed) | prove a discrete-time Lyapunov theorem; solve LQR; estimate a pendulum region of attraction in code |
| 2. Optimization and DP | Apr - Jun 2027 (~75 h) | [Boyd & Vandenberghe](https://web.stanford.edu/~boyd/cvxbook/) with [EE364a](https://web.stanford.edu/class/ee364a/index.html) (convex sets, functions, duality, gradient methods) | Sutton & Barto, RL: An Introduction, 2nd ed. (authors' site incompleteideas.net, link unconfirmed): MDPs, DP, TD | derive a dual; prove value iteration converges |
| 3. RL, practice and theory | Jul - Sep 2027 (~60 h, paper writing comes first) | [Recht, A Tour of RL](https://arxiv.org/abs/1806.09460v2); [CS285](https://rail.eecs.berkeley.edu/deeprlcourse) selected lectures | [Agarwal, Jiang, Kakade, Sun, RL Theory](https://rltheorybook.github.io/rltheorybook_AJKS.pdf), early chapters | implement PPO or SAC; state a sample-complexity bound and its assumptions |
| 4. Learning theory and ML | from Oct 2027 | Shalev-Shwartz & Ben-David, [Understanding Machine Learning](https://www.cambridge.org/core/books/understanding-machine-learning/3059695661405D25673058E43C8BE2A6) | [CS229 notes](https://cs229.stanford.edu/main_notes.pdf); Prince, Understanding Deep Learning (free from its website, link unconfirmed) | derive a generalization bound for a finite class |
| Later (PhD) | | nonlinear control in depth (Tedrake's notes point to Khalil, 2001) | | |

## Research papers alongside
- Phase 1: Dawson survey, arXiv 2202.11762; our base paper `openreview:N67DlqK5C4`.
- Phase 2: Berkenkamp et al., arXiv 1705.08551; Chang et al., arXiv 2005.00611.
- Phase 3: Postoyan et al. 2017 (IEEE TAC, discounted optimal control); Richards et al., arXiv 1808.00924.

## Weekly rhythm
| Slot | Use |
|---|---|
| 3 weekdays (1 h) | lecture or chapter |
| 2 weekdays (1 h) | papers (digest, part of a deep read) |
| Weekend (5 h) | 3 h exercises and code by hand, 2 h research |

## Rules
- A topic counts only after an exercise or code from a blank page. Watching does not count.
- Skip what you can already do: try the exercises first.
- Check the phase gate monthly; if behind, cut scope, not exercises.

## Study loop with Claude (so notes don't replace understanding)
1. Try first: read the section and write what you think it says before opening Claude's note.
2. Gaps: list what you can't follow; study only the prerequisite that blocks you.
3. Teach back: explain it from a blank page; ask Claude to find errors, not to rewrite it.
4. Do: one exercise, proof or small piece of code by yourself.
5. Revisit after about a week from memory.

## Daily plan, 1 h a day: 2026-12-04 to 12-17
Target paper (P): `openreview:N67DlqK5C4`; page numbers are from our deep-read note. MML = Mathematics for ML.
Each hour: 10 min recall yesterday from memory, 40 min work, 10 min write in your own words in `research/study-journal.md`.
Missed a day: continue where you stopped; don't double up.

| Day | Date | Study | Done when you have |
|---|---|---|---|
| 1 | Fri 12-04 | P p.1-3: abstract, intro, setup | written the system, policy, cost, goal, and a list of unknown words |
| 2 | Sat 12-05 | Self-check on eigenvalues (20 min, no book), then Boyd & Vandenberghe: convex sets | simulated a stable and an unstable 2x2 `x+ = Ax`; shown the positive semidefinite matrices form a convex set |
| 3 | Sun 12-06 | Positive definite matrices and linear matrix inequalities (Boyd & Vandenberghe) | derived by hand `V(x+) - V(x)` for `V = x'Px`, `x+ = Ax`, and said why finding `P` is a convex problem |
| 4 | Mon 12-07 | [Tedrake, Lyapunov](https://underactuated.csail.mit.edu/lyapunov.html): the main idea | stated a discrete-time Lyapunov theorem |
| 5 | Tue 12-08 | Epsilon-delta definition of stability | proved stability of `x+ = 0.5x` from the definition |
| 6 | Wed 12-09 | Discounted cost, value function, Bellman equation | computed J for scalar `x+ = ax`, cost `x^2`, and checked Bellman |
| 7 | Thu 12-10 | Review, no new material | answered P's teach-back questions 1-2 without notes |
| 8 | Fri 12-11 | Scalar LQR and the Riccati equation | derived the scalar discounted Riccati equation |
| 9 | Sat 12-12 | P Example 3.3 (p.4) | tried to get the threshold 1/3 by hand |
| 10 | Sun 12-13 | Code the scalar example | plotted closed-loop trajectories for several discount factors |
| 11 | Mon 12-14 | P Def 4.1, Thm 4.2 (p.4-5) | built an example where V rises in one step but the 2-step average falls |
| 12 | Tue 12-15 | P proof, App. A (p.13), M = 2 | judged whether the norm step we flagged is really a gap |
| 13 | Wed 12-16 | P section 5 (p.6-8) | written what is checked and what is not proved |
| 14 | Thu 12-17 | One-page explanation of P | listed weak spots; plan the next two weeks and the pendulum run |

## Progress log
- 2026-12-03: created. Nothing completed yet.
- 2026-12-03: Mathematics for ML (Part I) replaces 18.06 + 18.05 as the main Phase 0 text. It does not cover proofs/analysis, differential equations or control (Phase 1), or deeper optimization and probability (Phases 2-4).
- 2026-12-04: priority confirmed: theory, math, RL and general ML/AI first. Distributed training on 4 GPUs is a later side skill, learned when an experiment needs it; the daily plan is unchanged.
- 2026-12-04: owner reports Mathematics for ML finished (Phase 0 main text); proofs/analysis practice still open. Days 2-3 of the daily plan changed to start Boyd & Vandenberghe.

## Optimization reading order (found by web search 2026-12-04; contents not read)
1. [Boyd & Vandenberghe, Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/): main book.
2. [Garrigos & Gower, convergence theorems for gradient methods](https://arxiv.org/abs/2301.11235): proofs for GD and SGD.
3. [Bubeck, Convex Optimization: Algorithms and Complexity](https://arxiv.org/abs/1405.4980): rates and limits.
4. [Jain & Kar, Non-convex Optimization for ML](https://arxiv.org/abs/1712.07897): non-convex problems.
