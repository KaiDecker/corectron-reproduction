# NeurIPS 2026 reproduction submission worksheet

| Field | Value |
| --- | --- |
| Paper | Simple Projection-Free Algorithm for Contextual Recommendation with Logarithmic Regret and Robustness |
| Paper version and target | arXiv 2603.20826v2, Figure 1 left, Appendix H.1 Linear with optimal-action feedback |
| Verdict | Verified |
| Scale | 210 runs and 2,100,000 decisions across 3 methods, 7 coefficients and 10 matched seeds |
| Result | 6.351419 CoRectron-L, 15.336033 ONS, 15.403588 projected OGD |
| Compute | Intel i5-13400F, Windows, four CPU seed workers, one BLAS thread per worker, 38.1 s formal elapsed, zero incremental spend |
| Modal CPU reproduction | 210 fresh runs and 2,100,000 decisions, formal sweep 53.281 s, personal billed cost $0. [Modal evidence](results/modal/README.md) |
| GitHub release | [corectron-reproduction v1.0.0](https://github.com/KaiDecker/corectron-reproduction/releases/tag/v1.0.0) |
| Public Static Space | [KaiDecker/corectron-reproduction](https://huggingface.co/spaces/KaiDecker/corectron-reproduction) · [Live report](https://kaidecker-corectron-reproduction.static.hf.space/) |
| Public Agent Trace Dataset | [KaiDecker/corectron-reproduction-agent-trace](https://huggingface.co/datasets/KaiDecker/corectron-reproduction-agent-trace) |
| Agent | OpenAI Codex. Exact model label and prior-reproduction answer to be supplied by the participant for the form. |
| Participant involvement | Selected the paper and official claim, specified the experimental protocol and publication scope, and set the zero-spend and Modal conditions. |

CoRectron-L achieved 41.42% of tuned ONS regret and 41.23% of tuned projected OGD regret. Its 95% interval is disjoint from the ONS interval. The three means reproduce Figure 1 to its printed precision. Thirty selected per-seed values matched the author's checksum-verified archive within `7.11e-15`. The implementation was independent, with seeds, sampling order and tie rules taken from the author's subsequently published source. The result assesses the published seed protocol. [Report](REPORT.md)

The organizer requires a public Space with code, environment, results, run logs, verdict and a Hub trace dataset. The public rules still showed the form and exact starter layout as TBD on December 1. The completed cloud acceptance supports the Best Reproduction on Modal entry. [Official claim](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers#2603.20826) · [Official rules](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README) · [Modal instructions](MODAL_REPRODUCTION.md) · [Best RL Environment material](https://github.com/KaiDecker/corectron-reproduction/blob/main/rl-environment/SUBMISSION.md)

The Space evidence and Agent Trace Dataset were published from the GitHub v1.0.0 upload bundles. This worksheet adds the verified destinations and current submission status. [GitHub release and downloads](https://github.com/KaiDecker/corectron-reproduction/releases/tag/v1.0.0)
