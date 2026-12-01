# CoRectron — RL Environment for Scientific Reproduction

Three Harbor tasks evaluate an agent's ability to implement, validate, and reproduce Shinsaku Sakaue's linear contextual recommendation experiment. The tasks use the existing independent simulator and frozen Figure 1 evidence from this repository. [Paper v2](https://arxiv.org/abs/2603.20826v2) · [Original reproduction v1.0.0](https://github.com/KaiDecker/corectron-reproduction/releases/tag/v1.0.0)

| Task | Agent work | Verifier evidence |
| --- | --- | --- |
| [Implement CoRectron-L](tasks/implement-corectron-l/instruction.md) | Implement the cumulative residual and regularized second-order update. | Compare 66 intermediate weights with direct linear solves and replay the policy over fresh contexts. |
| [Implement and Validate ONS](tasks/implement-ons/instruction.md) | Implement scaled Online Newton Step and its metric projection. | Compare 66 intermediate weights, including active ONS projections, and solve six standalone metric projections independently. Replay the policy on fresh contexts. |
| [Reproduce Figure 1](tasks/reproduce-figure1/instruction.md) | Implement both learners and write executable protocol and summary functions for a 7-point, 10-seed sweep. Projected OGD is supplied. | Execute all 210 runs with the candidate code, validate the measured rows, and test means, Student-t intervals, coefficient selection, ratios, and verdict on measured and independently generated result tables. |

The task images include equations, a paper link, the starter policy, a deterministic smoke stream, and a normalized action interface. The paper itself is available from arXiv under its nonexclusive distribution license. [Paper and interface notes](shared/paper-notes.md) · [arXiv license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

## Inputs and evaluation

Harbor builds a separate verifier image from `tests/`. The agent image is built from `environment/`. Docker Compose puts both phases on `network_mode: none`. Harbor transfers only `/app/submission/policy.py` to the verifier. The normal agent image contains neither the verifier nor the reference solution. Harbor's Oracle injects the reference implementation for positive-control runs. The verifier copies the candidate to a read-only workspace and evaluates it as a restricted Linux user, with a root-only test directory and result logs. The candidate receives the current context and past action feedback. The raw preference, utilities, next context, and private seed remain in the verifier. [Harbor task format](https://harborframework.com/docs/tasks) · [Terminal-Bench Science](https://github.com/harbor-framework/terminal-bench-science)

Every trial draws two fresh private seeds. For each 160-round episode and applicable coefficient, check that the selected action maximizes the independent reference's predicted utility, allowing equal scores. The public-seed Figure 1 run uses seeds 0–9 and all 10,000 decisions per configuration. It also checks each recommendation with the reference, under the candidate's actual action history. The verifier records the difference from the original Windows archive as an experimental comparison. Cross-platform ties and choices within numerical tolerance can produce different valid trajectories. The public seeds can be reconstructed from the publication protocol. The private checks assess implementation on unseen inputs. The verifier also challenges the summary with independently generated rows in all three verdict regimes. Each task receives binary reward 1 when the required checks pass and 0 on a scientific rejection.

## Run locally

Use Harbor 0.27.0, a Linux Docker engine and Docker Compose v2. Builds download the Python 3.11.6 base image and pinned NumPy and SciPy wheels. Each running container requests one CPU and 1536 MB RAM. For Docker Desktop, use Linux containers.

```sh
pip install harbor==0.27.0
harbor run -p rl-environment/tasks/implement-ons -a oracle -e docker -n 1
sh rl-environment/run_acceptance.sh work/harbor-new
```

The acceptance script runs Oracle, Harbor Nop, a deliberately wrong algorithm, and a constant-output baseline for each task. The latter two use Oracle as a deterministic loader of the fixture. The Figure 1 constant-output fixture implements the learners and substitutes the published numbers for data-driven analysis. The smaller tasks use a constant zero-weight policy. Each job writes Harbor run logs and actual rewards. `build_tasks.py` recreates the three task trees from shared source and the immutable reproduction inputs.

[Competition material](SUBMISSION.md) · [Acceptance results](acceptance/README.md) · [Archive of local evidence](acceptance/)
