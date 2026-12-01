# CoRectron reproduction v1.0.0

**Verified.** The independent implementation reproduces the linear comparison in Figure 1 of arXiv v2 at the precision printed in the paper. The frozen local CPU campaign ran 210 configurations and 2,100,000 decisions in 38.1 seconds at zero incremental cost.

| Method | Best coefficient | Paper mean | Reproduced mean |
| --- | ---: | ---: | ---: |
| CoRectron-L | 0.001 | 6.351 | 6.351419 |
| ONS | 0.1 | 15.34 | 15.336033 |
| Projected OGD | 1 | 15.40 | 15.403588 |

CoRectron-L reached 41.42% of ONS regret and 41.23% of projected OGD regret. The CoRectron-L and ONS 95% Student-t intervals are disjoint. The three algorithms and simulator are independent implementations. The later author repository supplied seed identifiers, the sampling order, and tie-breaking. The largest absolute difference across 30 selected seed results was `7.11e-15`. This is a fixed-protocol computational reproduction. Evaluation on fresh random sequences remains open.

The release includes the full evidence, independent numerical checks, a clean-environment verification log, a sanitized agent trace, a Static Space bundle, an Agent Trace Dataset bundle and a documented Modal CPU entry point. The clean verification recomputed the archived summary and replayed 21 configurations × 250 rounds with maximum absolute difference zero. Modal cloud execution is pending account credit verification. [Report](https://github.com/KaiDecker/corectron-reproduction/blob/v1.0.0/REPORT.md)

On Windows, verify the downloadable release ZIP or clone the v1.0.0 tag with `git -c core.autocrlf=false clone --branch v1.0.0 https://github.com/KaiDecker/corectron-reproduction`. The archive verifier checks the source hashes byte for byte. Git's automatic CRLF conversion changes those hashes.
