# CoRectron paper and simulator interface

Use Shinsaku Sakaue's paper *Simple Projection-Free Algorithm for Contextual Recommendation with Logarithmic Regret and Robustness*, arXiv:2603.20826v2. Sections 2, 3, 5.2 and Appendix H.1 contain the relevant interaction, update, linear lift and experiment design. [Paper v2](https://arxiv.org/html/2603.20826v2)

At round `t`, the evaluator supplies a ten-dimensional context `z`. A 10-choose-5 action holds exactly five entries of `1/sqrt(10)`. The recommendation maximizes the top-five score sum. The user action is revealed after the recommendation, and the lifted residual is `g = vec((x_hat - x_user) z^T)` with row-major ordering. The evaluator computes regret privately from `u_t @ (x_user - x_hat)`. `contract.py` implements selection with higher-index tie preference, lifting and projected OGD.

CoRectron-L starts with `A = 100c I`, `s = 0` and `w = 0`. Update `A ← A + gg^T`, `s ← s + g`, and set `w ← -A⁻¹s`. A dense solve or a stable rank-one update is valid. ONS starts with `A = 100c I`, `w = 0`, scales the residual to `h = 0.1g`, updates `A ← A + hh^T`, and computes `y = w - 2A⁻¹h`. Its next weight minimizes `(v-y)^T A (v-y)` on `||v||₂ ≤ 1`. Projected OGD takes a step of `0.02/c` before Euclidean clipping to the unit ball.

The Paper URL is available on the host. The bundled notes contain the formulas and protocol needed in the offline task image. The smoke command uses a public synthetic feedback sequence unrelated to the grading episodes.
