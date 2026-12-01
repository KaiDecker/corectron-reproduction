---
license: mit
language:
- en
pretty_name: CoRectron reproduction agent trace
tags:
- reproducibility
- contextual-recommendation
- agent-trace
configs:
- config_name: default
  data_files:
  - split: train
    path: agent-trace.jsonl
---

# CoRectron reproduction agent trace

This dataset contains a sanitized, curated action log of the OpenAI Codex session that independently reproduced the linear comparison in Figure 1 of arXiv:2603.20826v2. Each record identifies a stage, date, action and observed outcome. It records operational decisions, checks and failures alongside successes. The `train` split is the Hub viewer's default split name for this single sequence of records.

The trace was prepared from the research log and experiment evidence. It includes no raw conversation export, credentials, private filesystem paths, or hidden preference vectors. The local formal campaign produced 210 results. Modal preparation remains separate from that local evidence.

[Paper](https://arxiv.org/abs/2603.20826v2) · [Reproduction release](https://github.com/KaiDecker/corectron-reproduction/releases/tag/v1.0.0) · [Public report](https://huggingface.co/spaces/KaiDecker/corectron-reproduction)
