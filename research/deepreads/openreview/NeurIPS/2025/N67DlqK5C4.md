---
id: openreview:N67DlqK5C4
title: Certifying Stability of Reinforcement Learning Policies using Generalized Lyapunov Functions
venue: NeurIPS 2025
pdf: raw-data/pdfs/openreview/NeurIPS/2025/N67DlqK5C4.pdf
status: done
read: full text (all 26 pages; proofs in App. A, C, E read, not re-derived)
date: 2026-12-02
---
# Certifying Stability of RL Policies using Generalized Lyapunov Functions
Long, Cortés, Atanasov (UCSD). Code: github.com/ExistentialRobotics/Generalized_Policy_Stability (p.2).

## Why this paper
RL policies come with no stability guarantee, and a one-step Lyapunov decrease is hard to find for them. The paper relaxes
the decrease to "on average over M steps" and uses the RL value function as the starting point of the certificate.
It sits in your learning + guarantees direction, close to neural-Lyapunov control and flexible-step MPC.

## Formal setup (p.3)
Deterministic discrete-time system x₊ = f(x,u), f locally Lipschitz, policy π with π(0)=0, f(0,0)=0. Cost: discounted
J_γ^π(x₀)=Σγᵏℓ(x_k,π(x_k)). Goal: certify asymptotic stability of x₊ = f(x,π(x)).
Linear part: x₊=Ax+Bu, ℓ=xᵀQx+uᵀRu, **A, B known**, (A,B) stabilizable, (A,C) detectable (Assumption 3.1, p.4).

## Main results
- **Def 4.1 / Thm 4.2 (p.4-5).** V≥0 continuous, V(0)=0, and there exist M and weights σ_i(x)≥0 with (1/M)Σσ_i ≥ 1 such that
  (1/M)Σ_{i=1..M} σ_i(x) V(x_i) < V(x) for x≠0. Then the origin is asymptotically stable, if π is Lipschitz. Related to
  k-inductive verification (Remark 4.3); proof adapted from Fürnsinn et al. (refs in paper).
- **Thm 3.2 (from Postoyan et al. 2017) vs Thm 4.4 (p.4-5).** The discounted LQR value J*_γ alone is not a Lyapunov function.
  J* plus a quadratic residual (1/ϖ)xᵀS₀x is one if LMIs hold and γ > a bound. Thm 4.4 gives multi-step LMIs (10a-c) and
  bound (12); with σ₁=M it reduces to the one-step result (Remark 4.5), so it is never worse.
- **Example 3.3/4.7 (p.4-6).** Scalar system: true threshold γ*=1/3. One-step LMI bound: γ>0.8090. M=2 with optimized weights:
  0.6229. Fig. 2: the bound falls toward 1/3 as M grows (about 0.38 at M=10, my reading of the plot).
- **Sec 5 (p.6-8).** Nonlinear: V = |J_RL(x)−J_RL(0)| + |φ(x;θ₁)−φ(0)| + β‖x‖² (16), φ a neural residual, σ(x;θ₂) a network
  with softmax scaled to sum M. Trained by minimizing mean ReLU(F(x_k)) over sampled states (15).
- **Sec 6 (p.8-10).** Joint synthesis of controller + certificate following Yang et al. 2024, verified with α,β-CROWN.
  Thm 6.2: the sublevel set S={V≤ρ} is an inner estimate of the ROA, even though S is no longer forward invariant.

## Assumptions audit
| Assumption | Where used | Restrictive? | If dropped |
|---|---|---|---|
| Deterministic dynamics | everywhere (p.3) | yes | stochastic version is listed as future work (p.10) |
| A, B known; J* exactly optimal | Thm 3.2, 4.4 | yes for theory | LMIs are not meaningful with an inexact J; the nonlinear part does not use this theory |
| π and f Lipschitz | Thm 4.2 stability proof (p.13) | mild | ε-δ argument fails |
| Known equilibrium at 0 | all | yes | authors list "unknown equilibrium" as future work |
| Ball of radius δ around 0 excluded | Remark 5.2, App D.2 | **yes**: δ=0.5 for cartpole, 0.05 for pendulum | the condition is then not checked near the goal |
| Fixed M and σ (fixed σ in Sec 6) | Remark 6.3 | yes | learned σ cannot be formally verified with current tools |

## Method in one pass
Take a trained policy and its value function. Add a learned residual so V is positive definite. Learn weights σ so that a
weighted average over the next M states decreases. The key trick: allow transient increase, so a certificate exists for
policies where no one-step Lyapunov function is easy to find.

## Evidence audit
- **Sec 5 is a sampled check, not a formal certificate.** Table 1 (p.8): the decrease condition holds for 100% of 10,000 sampled
  states (pendulum, M=15) and 1,000,000 (cartpole, M=20). It uses rollouts of the simulator, so it speaks about the model,
  not a real system. No Lipschitz or probabilistic bound is given.
- **I did not find a one-step baseline in Sec 5**, although the contributions (p.2) say classical single-step methods fail
  on these benchmarks. I also found no ablation without J_RL (does the value function matter, or would any network do?).
- Table 2 (p.8): learned weights concentrate on late steps (30-38% of weight in the last 20% of the horizon).
- **Sec 6 gains are modest and cost more.** Table 3 (p.10), 10 seeds, M=1→3: ROA volume pendulum 42.9→89.2 (large),
  path tracking 21.8→23.9, quadrotor 103.5→113.7 (about 10%). Verification time: quadrotor 2,210→5,629 s; pendulum 11.7→39.2 s.
  Only the authors' own M=1 setting is compared; no other baseline appears here.
- Networks are tiny (width 8 controllers, App F.4); systems have 2-6 states. Authors say high-dimensional systems are untested (p.10).
- Training time 40 min (pendulum) / 4 h (cartpole) on one RTX 4090 (App D.3). Code released.

## Not verified / uncertain
- I did not re-derive any LMI or proof. Thm 4.4 is proved only for M=2 ("the general case follows analogously", App C, p.15).
- **Possible gap, App A (p.13):** the stability part claims ‖x_{k_{j+1}}‖ ≤ ‖x_{k_j}‖ "by construction", but the construction only
  gives V(x_{k_{j+1}}) < V(x_{k_j}). Decrease of V does not give decrease of the norm. The sublevel-set argument used in App E
  would likely repair it. This may be my misreading.
- **Possible gap, Thm 6.2 / App E (p.17-18):** S is not forward invariant (p.9). In case 2 the proof re-applies the condition at
  x_{k+2} although it only holds on S, and V(x_{k+2}) ≤ cV(x_k) with c=2(1−ᾱ)/σ̲, which can exceed 1. I could not see why x_{k+1}
  or x_{k+2} stays in S for starts near the boundary of S. Worth checking before building on S ⊂ ROA.
- Fig. 2 values for M>2 are read from a plot. No numbers are given in the text.
- The abstract's "certifies" is formal only in Sec 6; in Sec 5 it means the sampled check above.

## Extension ideas (hypotheses, unchecked)
1. **Forward-invariance-aware version of Thm 6.2.** *Why:* the possible gap above. *Already done?* `search "generalized Lyapunov"`
   returns only this paper; `search k-induction` returns nothing (weak evidence: corpus is abstracts only).
   *Cheapest test:* a 1-D or 2-D system with M=2 where x_{k+1} leaves S while (18) holds on S; if one exists the theorem needs a fix.
2. **From 100% on samples to a probabilistic or Lipschitz-based certificate**, and a stochastic-policy version. *Why:* Sec 5 only
   samples; stochastic robustness is the authors' own future work. *Already done?* a query for stochastic RL stability certificates
   returned no match; not searched further. *Cheapest test:* on their pendulum policy, compare the empirical violation rate with a
   bound computed from the Lipschitz constant of F on a grid.
3. **Does the value function help in the nonlinear case?** *Why:* the paper motivates J_RL by LQR, but Sec 5 has no ablation.
   *Cheapest test:* train a generalized certificate with φ only (no J_RL) on the same SAC/PPO policies; compare needed M and loss.

## Learning roadmap
Order, with a self-check for each:
1. Discrete-time Lyapunov stability and the ε-δ proof (Khalil 1996, Thm 3.3, ref in paper). *Check:* prove Thm 4.2 for M=2 yourself, with the fix for the norm issue.
2. Discounted LQR and the ARE (Anderson & Moore 1990; Postoyan et al. 2017, both refs in paper). *Check:* reproduce Example 3.3, γ*=1/3 and 0.8090.
3. LMIs / Schur complements (general topic, not from the paper). *Check:* solve Thm 3.2 LMIs for a random stable system in CVXPY or similar.
4. k-induction and flexible-step MPC (Brain et al. 2015; Wooding & Lavaei 2024; Fürnsinn et al. 2023, 2025, refs in paper).
5. Neural Lyapunov control and verification: Chang 2019, Wu 2023, Yang 2024 (`pmlr:v235/yang24f`), α,β-CROWN (Wang 2021).
**One-week plan.** Day 1-2: steps 1-2 and Example 4.7 by hand. Day 3: implement Thm 4.4 LMIs for M=2, reproduce 0.6229 and the curve of Fig. 1.
Day 4: write the counterexample search for idea 1 in 1-D. Day 5-6: run their code on the pendulum and check Table 1. Day 7: run the idea-3 ablation, write one page.

## Teach-back questions
1. Why does decrease of an M-step weighted average imply asymptotic stability, and where is the Lipschitz assumption used?
2. Why can the discounted value function fail to be a Lyapunov function, and what does the quadratic residual fix?
3. Why does Thm 4.4 contain Thm 3.2 as a special case, and what does that say about feasibility?
4. What exactly is verified in Sec 5, and what is verified in Sec 6?
5. Why is S not forward invariant under (18), and what does Thm 6.2 claim anyway?

## Related in the corpus
- `pmlr:v235/yang24f` (ICML 2024): the joint-synthesis formulation Sec 6 builds on (a ref of this paper).
- `openreview:IT12Radlnq` (NeurIPS 2025): Zubov sampling for stabilizing neural controllers, same ROA goal.
- `pmlr:v331/shi26a` (L4DC 2026): certified training with branch-and-bound for Lyapunov-stable control; targets the verification cost this paper reports.
- `arxiv:2611.37732` (arXiv 2026): maximal Lyapunov functions for deep-RL controllers on Lie groups; same RL-policy certificate theme.
- `pmlr:v242/zhang24a` (L4DC 2024): Lyapunov-guided exploration for unknown high-dimensional systems.

## Candidate lines for notes/ideas.md
- Multi-step ("on average") Lyapunov certificates for learned policies: check whether Thm 6.2's S ⊂ ROA needs forward invariance (N67DlqK5C4, App E).
- Sec 5 certifies only by sampling: probabilistic/Lipschitz certificate for the same policies, then stochastic dynamics.
- Ablation: is the RL value function needed in the nonlinear certificate, or does any network work?
