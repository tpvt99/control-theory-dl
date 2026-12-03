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

## Progress log
- 2026-12-03: created. Nothing completed yet.
- 2026-12-03: Mathematics for ML (Part I) replaces 18.06 + 18.05 as the main Phase 0 text. It does not cover proofs/analysis, differential equations or control (Phase 1), or deeper optimization and probability (Phases 2-4).
