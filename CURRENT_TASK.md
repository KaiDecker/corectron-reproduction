# Current task

Independently reproduce Figure 1's left panel for CoRectron-L, ONS, and projected OGD. The official English prompt provided by the user governs claim assessment. The final experimental protocol fixes full scale, the coefficient grid, the feedback boundary, timing, and reporting requirements.

Acceptance requires 210 completed independent re-runs on matched sequences, separate correctness and timing evidence, per-seed results and round curves, selected-coefficient and paired statistics, an English report with an explicit verdict, and a sanitized action trace. See [Experiment plan](EXPERIMENT_PLAN.md) and [Compute budget](COMPUTE_BUDGET.md).

## Paused on 2026-11-30

The user asked to stop for today and continue tomorrow. The protocol and initial cost estimate are recorded. The first-pass environment and all three learner updates are written in `src/linear_env.py` and `src/learners.py`. No correctness checks, timing pilots, or formal sweeps have been run. No background experiment is active.

On resumption, implement and run the correctness checks and single-process pilot first, then revise the compute estimate before launching the full sweep. See [handoff](work/handoff-2026-11-30.md).

## Completed on 2026-12-01

The correctness suite, five timing pilot configurations, and all 210 formal runs completed. All acceptance outputs are indexed in [English report](REPORT.md). The verdict is **Verified** at Figure 1's reported precision. The best means were 6.351419, 15.336033 and 15.403588. The selected ONS and CoRectron-L intervals were disjoint, and both ratios were below 0.5. All 30 selected per-seed regrets agreed with the checksum-verified author archive within `7.11e-15`. The next project phase is deferred under the user's current scope. [Final handoff](work/handoff-2026-12-01.md)

## Publication and competition preparation

Publish the frozen evidence under the standardized GitHub and Hugging Face names. Use the archived data and a 250-round seed-0 prefix replay across all 21 configurations for a clean-environment check. The published results come from the original local formal campaign. Modal acceptance requires verified account credit and zero additional personal cost. The RL audit is complete. Environment implementation and the final format decision wait for GenPQR. [Submission worksheet](SUBMISSION.md) · [Clean-environment validation](results/release-check.log) · [RL feasibility](RL_ENV_FEASIBILITY.md)

GitHub and Hugging Face publication and archive verification are complete. The release's tag checkout passes when source line endings are preserved. Modal evidence awaits free credit confirmation and an authenticated workspace. Formal competition submission awaits the organizer's form. Harbor and OpenEnv selection and implementation await completion of GenPQR. [Publication handoff](work/publication-handoff.md)

## Harbor milestone

The user selected Harbor for the Best RL Environment entry. The task bundle contains independent implementation and validation assignments for CoRectron-L, ONS and Figure 1. Acceptance requires twelve local Docker trials, including positive Oracle and three negative controls per task, plus evaluator-held fresh seeds. The original v1.0.0 evidence remains the source for fixed-seed comparisons. The optional Codex rollout requires an authenticated model interface with confirmed zero incremental cost. [Harbor tasks](rl-environment/README.md) · [Award worksheet](rl-environment/SUBMISSION.md)

All twelve local Harbor baseline trials completed on 2026-12-01. All Oracle rewards were 1 and all negative-control rewards were 0. After the user authorized relay fees, Codex completed one live rollout per task at the configured model and reasoning effort. All three live Harbor rewards were 1. Relay token use is recorded and the billed dollar amount is unavailable from the API response. [Baseline acceptance](rl-environment/acceptance/README.md) · [Live Codex evidence](rl-environment/acceptance/codex/README.md)

## Modal award acceptance

The Desktop CLI authenticated via Clash and the full Modal CPU sweep finished on 2026-12-01. It returned 210 runs and 2,100,000 decisions in 53.281 seconds of formal campaign time. All three selected means and intervals match the Windows archive. All three temporary Modal Apps stopped, and the workspace billed cost was $0. The GitHub and Space evidence prepare the Best Reproduction on Modal entry. [Run instructions](MODAL_REPRODUCTION.md) · [Cloud evidence](results/modal/README.md)
