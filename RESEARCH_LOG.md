# Research log

## 2026-11-30 · source review and protocol lock

- The user supplied the official Claim and final full-scale protocol. Figure 1 on v2 p. 20 displays 6.351 for CoRectron-L, 15.34 for ONS, and 15.40 for OGD. Appendix H.2 identifies the respective selected coefficients as 0.001, 0.1, and 1. Figure 3 defines seed-level Student-t intervals. Appendix H discloses Apple M4 hardware and one BLAS/OpenMP thread.
- Section 2 defines action feedback and hidden utility regret. Section 3 and Algorithm 1 specify cumulative residuals and the rank-one second moment. Section 4 analyzes suboptimal feedback. Section 5.2 specifies `x z^T` lifting. Section 6 supports a quadratic-cost rank-one update. Appendix H Eqs. 77–79 fix the two baselines and page 21 specifies `2/sqrt(T)` for the OGD reference step size.
- A repository-name query for `CoRectron` found no matches. The author's public GitHub account exposed `projection-free-cr-public`, created on 2026-10-16, and `online-inverse-linear-optimization-code`. The former includes a linear configuration and data-generation details. The latter documents a NumPy implementation of the 2025 baseline. The reproduction uses its own implementation of the v2 equations and the earlier baseline paper for context.
- Inspected the author repository's pinned configuration, data handling, action tie rule, and timing scope before locking the plan. Author repository documentation cites later OS and CPython versions than v2. Use v2 as the source for the target numbers and its stated hardware/software. Treat the later repository as configuration evidence and check how its archived values relate to v2 after formal analysis.

[Paper v2](https://arxiv.org/html/2603.20826v2) · [2025 ONS paper](https://arxiv.org/abs/2501.14349) · [CoRectron source](https://github.com/ssakaue/projection-free-cr-public/tree/e67063dcf97c6871cea99905377372940558d590) · [2025 ONS code](https://github.com/ssakaue/online-inverse-linear-optimization-code)

## 2026-11-30 · pause

- Wrote the initial local CPU estimate before running any validation or experiments. Added first-pass independent environment and learner implementations and recorded local Python dependencies. Installed `threadpoolctl` to verify thread settings in the eventual runner.
- Stopped at the user's request before creating the runner or executing correctness tests, pilot timings, or formal runs. The claim has no local verdict yet.

## 2026-12-01 · validation and timing

- Cross-checked both second-order updates against direct solves, enumerated the action set, and verified the regret identity and the action-only learner interface. The independent SLSQP check initially encountered a line-search failure on the unscaled test objective. Dividing the reference objective and its Jacobian by the metric's largest eigenvalue preserves the minimizer. All four tests then passed, with maximum Mahalanobis KKT residual `6.223e-13` and maximum distance to the SLSQP solutions `3.629e-08`. The production projection solver stayed the same.
- Ran the prescribed isolated timing pilot and updated the compute estimate before starting the formal sweep. At `c=0.001`, ONS used 8,591 active projections and spent 5.322 of 5.824 learner wall seconds on them. Switched the auxiliary process CPU timer from per-round deltas to sampling over the full round loop because Windows timer resolution was too coarse.

## 2026-12-01 · formal sweep and assessment

- Ran 210 configurations over 2,100,000 rounds. Formal output checks confirmed complete coverage, one identical input hash per seed, distinct hashes for each of the ten seeds, all finite and monotonic regret curves, and exact agreement of every trace endpoint with its CSV result. The metadata confirmed both loaded BLAS libraries used one thread in all seed jobs. Formal elapsed time was 38.111 s on the local CPU.
- Selected coefficients were 0.001 for CoRectron-L, 0.1 for ONS, and 1 for projected OGD. OGD tied exactly at 1, 10, 100 and 1000, so the smallest tying coefficient was selected. The CoRectron-L ratios were 0.414150 vs. ONS and 0.412334 vs. OGD. Its interval was disjoint from the ONS interval. Both paired intervals for CoRectron-L minus half the baseline were strictly negative. Verdict **Verified**.
- Compared the selected configurations with 30 archived values from the author's repository. The three reference files matched the author manifest checksums. Maximum absolute seed difference was `7.11e-15`. Archive runtime provenance differs from v2 and the local implementation, so the comparison used regret values. [Author comparison log](results/author-reference-check.log)
- Reviewed both plots visually and delivered the analysis, all per-seed and round-level outputs, report and sanitized trace. [English report](REPORT.md) · [Sanitized trace](AGENT_TRACE.md)
