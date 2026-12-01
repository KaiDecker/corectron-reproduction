# Simple Projection-Free Algorithm for Contextual Recommendation with Logarithmic Regret and Robustness

Independent reproduction of the Figure 1 left-panel claim in arXiv v2. **Verified.** The archived local campaign covers 210 runs and 2,100,000 decisions and took 38.1 seconds on the local CPU at zero incremental cost. [Paper](https://arxiv.org/abs/2603.20826v2) · [English report](REPORT.md)

| Method | Best coefficient | Paper | Reproduction |
| --- | ---: | ---: | ---: |
| CoRectron-L | 0.001 | 6.351 | 6.351419 |
| ONS | 0.1 | 15.34 | 15.336033 |
| Projected OGD | 1 | 15.40 | 15.403588 |

The three algorithms and simulator were implemented independently from v2. The author's later public repository supplied seeds 0–9, the Gaussian sampling order, and higher-index tie-breaking. The 30 selected per-seed results agree with the author archive within `7.11e-15`. This verifies computational reproducibility on the published seed protocol. Performance over fresh seeds remains an open evaluation question. [Provenance](THIRD_PARTY_NOTICES.md) · [Reference comparison](results/author-reference-check.log)

## Reproduce

Use Python 3.11.6. The optional Modal runner is documented separately.

The v1.0.0 verifier checks executed source hashes byte for byte. On Windows, use the release ZIP or clone with `git -c core.autocrlf=false clone --branch v1.0.0 https://github.com/KaiDecker/corectron-reproduction` to preserve the recorded line endings.

```sh
python -m pip install -r requirements.txt
python verify_release.py
python reproduce.py --output results/new_run
```

The verification command checks the full archived dataset and replays 250 rounds of seed 0 at every coefficient and method. The last command launches a complete new sweep in a new directory. [Clean-environment verification](results/release-check.log) · [Formal results](results/figure1_linear/seed_results.csv) · [Formal log](results/figure1-linear.log)

![Convergence](results/figure1_linear/convergence.png)

[Coefficient sweep](results/figure1_linear/coefficient_sweep.png) · [Agent trace](AGENT_TRACE.md) · [Competition worksheet](SUBMISSION.md) · [Modal preparation](MODAL_REPRODUCTION.md) · [RL feasibility](RL_ENV_FEASIBILITY.md)
