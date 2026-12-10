---
id: openreview:3lbdS0A1N5
title: "TNODEV: Toolbox for Neural ODE Verification"
venue: TMLR 2026
pdf: raw-data/pdfs/openreview/TMLR/2026/3lbdS0A1N5.pdf
status: done
read: "full text (44 pages: body pp.1-13, appendices A-F pp.17-44)"
date: 2026-12-08
---
# TNODEV: Toolbox for Neural ODE Verification

> **In short:** A MATLAB verifier for neural ODEs: random falsification first, then branch-and-bound over the *input set* using a cheap interval reachability step (continuous-time mixed monotonicity, CTMM).
> **Distrust:** "SAFE" means safe only *if* the non-validated `ode45` integration and the floating-point Jacobian bounds are exact (the authors say so, App. D.1). Also, three of the six safe sets were chosen by the authors, and the ACC initial set was widened so that refinement would be needed.
> **For us:** this is finite-horizon reachability, not Lyapunov certificates, so it does not scoop Track A. It offers a "stricter check" tool and a clean statement of what soundness means in practice (I2, direction 2).

## Why this paper (3 lines)
Earlier neural-ODE tools (NNVODE, NNV 2.0, CORA, GoTube) make one reachability call per query and stop. TNODEV adds the standard NN-verifier loop (falsify, bound, split) to the continuous-time setting.
For the owner, it is a worked example of a *formal* closed-loop check on neural controllers, which is what our sampled certificates are measured against (direction 2, I2, I24).

## Formal setup
- Autonomous neural ODE $\dot x = f(x)$, $x(0)=u\in\mathcal X_{in}\subset\mathbb R^n$, with $f$ a NN; deterministic, continuous time, finite horizon $t_f$ (Eq. 1, p.1).
- Reachable set $\mathcal R(\mathcal X_{in})=\{\Phi(t_f,u)\}$ and tube $\mathcal R^{tube}$ over $[0,t_f]$ (Defs 1-2, p.4).
- Specification $(\mathcal X_{in},\mathcal P)$: either box safe-set inclusion $\Phi(t_f,u)\in[\underline s,\overline s]$, or classification robustness $\arg\max_j x_j=y^\star$ (Def. 3, p.5). For ACC the check is applied at each of the 50 control steps (App. B.6).
- Model classes: pure neural ODE, GNODE (ODE block between discrete layers), and a neural ODE plant under a discrete-time NN controller (p.6).
- Verdicts: SAFE, FALSIFIED or UNKNOWN (when the iteration limit $K$ or timeout $T_{max}$ is hit) (p.6).

## Main results
1. **CTMM reachability (Sec. 3.2, p.4-5).** CORA computes one interval tube over the full input set. Interval Jacobian bounds over that tube give a decomposition function $g$ with $g(x,x)=f(x)$ (via sign-stabilizing shifts $L_x$). Integrating the $2n$-dimensional monotone system $(\dot x,\dot{\hat x})=(g(x,\hat x),g(\hat x,x))$ gives a box that contains the reachable set (Eq. 2). The bracketing theorem comes from refs (Meyer et al. 2021; Coogan 2020), not from this paper.
2. **Thm 1 (p.22).** For a linear ODE block, a matrix-exponential lift followed by $M_+\underline x+M_-\overline x+c$ gives the tightest box around $\{Mx_0+c\}$. The proof is elementary and I followed it.
3. **Prop. 1 (p.35).** On linear dynamics the enclosure width depends only on the cell radius, so the ING heuristic's finite-difference score is exactly 0. In the implementation it is solver noise. This explains why ING fails on Spiral linear. I followed the proof; it is short.
4. **Lemma 3 / Prop. 2 (p.39).** If $g$ is $L$-Lipschitz in each argument, then width $\le 2e^{2Lt_f}\|r\|_\infty$ (Grönwall). If in addition the spec is robustly safe with margin $\gamma$ (Def. 6), splitting is fair (Def. 5: max radius $\to0$) and integration is exact, then the loop terminates SAFE after depth $d^\star=n\lceil\log_2(2C\|r\|/\gamma)\rceil$, $C=2e^{2Lt_f}$. That is exponential in $n$, and $C$ is exponential in $t_f$. Naive splitting is fair; MSIR and ING are not, in general.
5. **Completeness is out of reach (p.39).** The refinement loop can never output FALSIFIED (falsification runs once, before it). Measure-zero violations also escape random sampling.

## Assumptions audit
| Assumption | Where used | Restrictive? | What breaks without it |
|---|---|---|---|
| `ode45` integration exact (D4) | every SAFE verdict (App. D.1) | **yes**: it is the soundness gap | SAFE is not a certificate; Table 8 tests tolerances only empirically |
| Floating-point interval Jacobian = exact (D2) | Step 1 | mild (no outward rounding) | endpoints could shrink by a few ulps |
| CORA tube is valid (D1) | Step 1 | inherited from the external tool | everything downstream |
| Axis-aligned box sets / specs | Sec. 4.2 | **yes** for rotating dynamics and linear blocks | 4x looser than Star/zonotope on Spiral (Table 5); 29-30/50 vs 49-50/50 on MNIST (Table 3) |
| Fair splitting + margin $\gamma>0$ | Prop. 2 | yes: MSIR (the default) is not fair | no termination guarantee; the ING UNKNOWNs |
| Moderate input dimension | Sec. 5.3 | yes (n ≤ 12 with refinement) | $2^{784}$ cells, so no refinement at all on MNIST |

## Method in one pass
1. Sample 1000 points (corners, centre, random), integrate; any violation → FALSIFIED (Alg. 1, p.8).
2. Queue $\{\mathcal X_{in}\}$; pop batches of $b=5W$ cells; run CTMM reach on each in parallel; a cell inside the spec → SAFE.
3. Otherwise split one input coordinate. Naive: largest radius. MSIR: $\arg\max_i r_i\max_k|J_{ki}|$. ING: finite-difference gradient of the width, costing $n$ extra reach calls.
**Key trick:** one CTMM call is cheap enough (0.3 s vs 4.2 s NNV, 25 s CORA on Spiral, Table 5) to sit inside a split loop. Refinement makes up for the looser boxes.

## Evidence audit
- Six safe-set benchmarks (Spiral linear/nonlinear 2D, FPA 5D, Cartpole 12D with a CT-RNN controller, ACC 8D linear/nonlinear) and MNIST GNODE (two nets, 50 images, ε=0.5/255). One AMD 16-core CPU, MATLAB. Code: github.com/ab-sayed/TNODEV (per the paper, p.17).
- 11 of 18 benchmark-heuristic runs SAFE, 3 FALSIFIED, 4 UNKNOWN (all ING) (Table 2). Each timing is a single run, with no spread. The FALSIFIED runs depend on random draws.
- **No head-to-head with a full pipeline exists**, so the evidence that refinement matters is one case: on FPA, single NNV and single CTMM calls are both inconclusive and MSIR certifies (App. B.4, Fig. 8). There is no baseline that wraps NNV or CORA in the same split loop. That is the obvious control, and it is missing.
- The speed-vs-tightness comparison uses different geometric objects per tool ($\mu$ for NNV is the volume of its bounding box, p.24).
- The MNIST comparison runs *without* refinement, so the paper's headline contribution is not exercised there. TNODEV loses on verified count and wins on time (5-200x).
- Self-chosen safe sets (Spiral, FPA, Cartpole) and a widened ACC initial set (p.10, App. B.6) mean the specs were tuned to make refinement useful. The authors state this openly.
- In Table 10, ACC shows a 16.9x speed-up on 16 workers. The authors explain that the serial and parallel runs follow different refinement paths. Honest, but it means wall-clock comparisons depend on scheduling.

## Not verified / uncertain
- **Soundness of SAFE in practice.** The guarantee rests on non-validated `ode45` (RelTol 1e-3). Table 8 shows enclosures move ≤ 8.6e-7 when the tolerance is tightened, but all three settings use the same solver. I did not run the code.
- **Lemma 3's constant.** $L$ is the Lipschitz constant of $g$, which depends on the Jacobian bounds over the *full-input* tube. The paper gives no value of $L$ or $C$ for any benchmark, so I cannot tell whether $d^\star$ is meaningful or astronomically large. I followed the Grönwall step; I did not check that $g$ built by sign-stabilization is Lipschitz with the claimed constant.
- The CTMM bracketing theorem (D3) and the $L_x$ construction are cited from refs (Meyer et al. 2021; Sayed et al. 2026), not proved here. I did not read those.
- Whether "first end-to-end verifier for neural ODE" holds: the claim is relative to Table 1 only. A one-word corpus search found only this paper and a same-author arXiv paper.
- I did not check the MSIR/naive ACC nonlinear inversion (20 vs 29.6 min). The authors call their explanation a hypothesis (p.36).

## Extension ideas (hypotheses, unchecked)
- **Idea A: sound finite-horizon checks as the "stricter check" in direction 2.** Use a verifier of this type (closed-loop NN controller + plant, box specs) to test policies whose sampled Lyapunov/barrier checks pass.
  - *Why plausible:* the paper's own Spiral case shows 1000 samples catching a violation, and refinement certifying what single calls miss. Both ends of a sampled-vs-sound gap are measurable.
  - *Already done?* Search "closed-loop verification neural" (8 hits) and "reachability neural network controller" (6): `nips:2024/d5a25f990ffa1cb759cc88916d7fbe96` (verified safe RL for NN dynamics), `pmlr:v283/ajeyemi25a`, `rss:rss22/p191`. These are about certified training or reachability, not a *study of sampled-check false passes*. Abstracts only.
  - *Cheapest test:* a pendulum or Cartpole RL policy that passes the base paper's 100%-of-N sampled check; run interval reachability with splitting on its sublevel set for M steps; count cells that fail.
- **Idea B: margin-dependent cost of certification.** Prop. 2 says the depth grows with $\log(1/\gamma)$ per dimension. Does the verification cost of a learned certificate's decrease condition grow the same way as its margin shrinks near the goal?
  - *Why plausible:* this matches our repeated "excluded ball near the goal" weak spot (I5). There the margin goes to 0 at the equilibrium, so Prop. 2 cannot apply.
  - *Already done?* Not searched beyond the above.
  - *Cheapest test:* on a 2D linear system with a quadratic V, measure the BaB cells needed versus the radius of the excluded ball.
- **Idea C: validated re-check of only the final partition** (the authors' own plan, App. F). Not ours to pursue; noted so we do not propose it.

## Learning roadmap
1. Interval arithmetic and the tightest box of an affine map. *Check:* re-derive Lemma 2 (p.21-22). Source: Moore et al. 2009 (ref in the paper).
2. Mixed monotonicity and decomposition functions. *Check:* for $\dot x=Ax$, write $g$ and show the embedding system brackets the solution. Sources: refs Coogan 2020; Meyer, Devonport, Arcak 2021 (book).
3. Branch and bound in NN verification. *Check:* explain why input splitting gives an infinite tree while ReLU splitting gives a finite one (p.9). Sources: refs Bunel et al. 2020; Wang et al. 2021 (β-CROWN); corpus `arxiv:2612.06067`.
4. Grönwall and the termination argument. *Check:* reproduce Lemma 3 and the $d^\star$ formula.
5. General topic (general knowledge, not checked here): validated ODE integration (ref Sandretto & Chapoutot 2015).

**1-week plan (about 5 h, after the current base-paper plan):** day 1, read Sec. 3-4 and App. D. Day 2, derive Lemma 2 and Prop. 1 by hand. Day 3, implement naive interval BaB plus a closed-form linear propagator for a 2D linear ODE in Python and compare to Table 2 (Spiral linear, naive: 31 iterations, 16 subsets). Days 4-5, swap in a small tanh network with a CTMM-style bound and see where UNKNOWNs start.

## Teach-back questions
1. Why does $g(x,x)=f(x)$ guarantee that the enclosure collapses to the true trajectory as a cell shrinks?
2. Why can the refinement loop never return FALSIFIED?
3. Why is ING's score identically zero on linear dynamics?
4. What exactly must hold for a TNODEV SAFE verdict to be a mathematical certificate?
5. Why does interval propagation lose to Star sets on the MNIST linear ODE block, and how does $\|M\|_\infty$ quantify it?

## Related in the corpus
- `arxiv:2612.06821`: same first author, neural ODE verification for autonomous vehicles (abstract only; likely an application of this tool).
- `arxiv:2612.06067`: distributed αβ-CROWN, the discrete-NN BaB counterpart; it also uses plain floating point (the paper makes the same point about α-β-CROWN, p.37).
- `pmlr:v331/shi26a`: certified training with BaB for Lyapunov-stable neural control. This is the Lyapunov-side analogue of BaB verification.
- `pmlr:v283/ajeyemi25a`: NN-assisted interval reachability for CBF-based controllers (same interval-reachability family).
- `rss:rss22/p191`: parallel differentiable reachability for certified neural dynamics and controllers.
- `nips:2024/d5a25f990ffa1cb759cc88916d7fbe96`: verified safe RL for NN dynamic models (finite-horizon reachability in training).

## Candidate research questions
- How often does a policy that passes a sampled Lyapunov or barrier check fail a sound finite-horizon reachability check with input splitting? (matches I2 / direction 2)
- How does the cost of a sound verification (cells, time) scale with the certificate's margin near the goal, and does it diverge as the excluded ball shrinks? (matches I5)
- Does a sound check that passes in simulation still hold on a real low-cost arm, when floating-point and integration errors are replaced by model error? (matches I24; weak link)
