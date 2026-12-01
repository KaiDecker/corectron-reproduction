# Experiment plan

Protocol fixed before validation, the timing pilot, and formal runs. Scope is the left panel of Figure 1 in arXiv v2, Appendix H.1, under the official prompt supplied in the chat and the user's final protocol on 2026-11-30 (Asia/Shanghai).

## Design

- Linear contextual recommendation with `n=p=10`, `m=5`, `d=100`, `T=10000`, and optimal-action feedback. All learners start with zero weights.
- Legal actions have exactly five entries equal to `1/sqrt(10)` and five zeros. Recommend by exact top five. Resolve score ties toward larger item indices, following the public author repository discovered before validation.
- For seed 0 through 9, initialize NumPy `default_rng` (PCG64), draw an i.i.d. standard-normal `10 × 10` weight matrix, divide it by its Frobenius norm, then draw 10,000 independent standard-normal contexts from the same stream. Project contexts onto the unit ball. The author repository documents the seeds, RNG order, and tie rule. Reuse one immutable sequence of contexts, utilities, and optimal actions within each seed. Log input hashes.
- The learner receives only the current context and, after recommending, the selected user action. The evaluator computes regret as `u_t @ (optimal_action - recommended_action)`. No scalar utility or regret enters learner updates.
- For each of three methods and all ten seeds, sweep `c ∈ {0.001, 0.01, 0.1, 1, 10, 100, 1000}`. CoRectron-L uses `lambda=100c` and Algorithm 1 with Sherman–Morrison. ONS follows Eqs. 78–79 with `epsilon=100c`, `eta_sur=0.1`, `gamma_ons=0.5`, and Mahalanobis projection onto the unit Euclidean ball. OGD follows Eq. 77 with `eta=0.02/c` and Euclidean projection onto the unit ball.
- Execute 210 full runs (2,100,000 decision rounds). Keep validation and timing data in `work/` and formal output in `results/figure1_linear/`.

## Checks and decision

- Validate top-five against exhaustive enumeration of all 252 actions. Check deterministic data, action and context geometry, single-round and accumulated regret, and the recommendation/feedback interface. Compare CoRectron-L and ONS inverse updates with direct solves. Independently check Mahalanobis projection with a non-diagonal analytic KKT construction and a constrained optimizer, including cases where Euclidean clipping differs, and verify OGD against an explicit reference update.
- Before the formal sweep, run single-process, full-horizon timing pilots on seed 0 for CoRectron-L at `c=0.001`, ONS at `c=0.001, 0.01, 0.1`, and OGD at `c=1`. Record projection times and adjust the initial estimate using these timings. Do not use pilot regret in the formal analysis.
- Compute each coefficient's mean over ten seeds and then select the minimum per method, taking smaller `c` on an exact mean tie. Report per-coefficient Student-t 95% intervals, mean learner runtime and projection counts, per-seed traces, pointwise regret curves at best coefficients, and a sweep plot.
- Compare the best means with 6.351, 15.34, and 15.40. Verified requires both ratios below 0.5 and disjoint CoRectron-L and ONS 95% intervals under the full protocol. A ratio above about 0.6 or overlapping CoRectron-L and ONS intervals meets the official falsification example. A ratio in the 0.5–0.6 gap without that overlap is inconclusive for the claimed half-regret threshold. Report raw values and discrepancies regardless of category.
- Report paired differences `CoRectron-L − baseline` and `CoRectron-L − 0.5 × baseline` with two-sided Student-t intervals. All intervals at selected coefficients are descriptive because coefficients are chosen using the same seeds. The curve bands are pointwise.

## Sources

- [CoRectron paper v2](https://arxiv.org/html/2603.20826v2), Sections 2–4 and 6, linear lifting in Section 5.2, Figure 1, and Appendix H.
- [Public author configuration](https://github.com/ssakaue/projection-free-cr-public/blob/e67063dcf97c6871cea99905377372940558d590/configs/main_linear_t10000_s10.yaml) and [reproduction notes](https://github.com/ssakaue/projection-free-cr-public/blob/e67063dcf97c6871cea99905377372940558d590/docs/REPRODUCTION.md). Used for design details omitted by v2. The reproduction implementation is written independently from the published equations.
- [Sakaue et al. 2025](https://arxiv.org/abs/2501.14349), especially Appendix B.1, and the [public ONS baseline repository](https://github.com/ssakaue/online-inverse-linear-optimization-code).
