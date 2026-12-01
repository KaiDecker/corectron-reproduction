# CoRectron — RL Environment for Scientific Reproduction

**Award category:** Best RL Environment. **Format:** Harbor. The scientific target is the left panel of Figure 1 in the linear setting from arXiv 2603.20826v2. The original reproduction reports 6.351419 for CoRectron-L, 15.336033 for ONS, and 15.403588 for projected OGD. [Official claim](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers#2603.20826) · [Paper v2](https://arxiv.org/abs/2603.20826v2)

The candidate implements CoRectron-L, validates active Mahalanobis projection in ONS, and writes executable Figure 1 evaluation logic. Harbor runs Oracle, Nop, wrong-algorithm and constant-output controls in Docker. The verifier checks private observations, direct numerical solutions and measured results. Reported rewards are from local Harbor trials. [Tasks and execution instructions](README.md) · [Acceptance evidence](acceptance/README.md)

All 12 local Docker trials completed. Across the three tasks, Oracle earned 1 each and the nine negative controls earned 0 each. The Figure 1 Oracle executed 2.1 million decisions and arrived at Verified from its own measurements. Two fresh evaluator-held sequences tested each applicable method and coefficient. The local acceptance campaign used no model calls or paid compute. [Trial results](acceptance/trials.csv)

A subsequent live model run used Codex CLI 0.160.0 with `gpt-6.2-sol` and high reasoning effort. All three agent submissions independently earned reward 1 in Harbor. The Figure 1 candidate completed the full sweep with the three selected regrets matching the original result to six decimal places. [Live Codex evidence and usage](acceptance/codex/README.md)

[Original public reproduction](https://huggingface.co/spaces/KaiDecker/corectron-reproduction) · [Agent Trace Dataset for the original reproduction](https://huggingface.co/datasets/KaiDecker/corectron-reproduction-agent-trace) · [Public Harbor source and tasks](https://github.com/KaiDecker/corectron-reproduction/tree/main/rl-environment)

As of December 1, 2026, the organizer's award details and submission form are marked TBD. The listed submission deadline is December 13. [Official rules](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README)
