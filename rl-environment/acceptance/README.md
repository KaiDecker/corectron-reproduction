# Local Docker acceptance

The trials used Harbor 0.27.0 with Docker Engine 29.1.3 and Compose 2.40.3 in Ubuntu on WSL2. Both task phases ran with Docker networking set to `none` at runtime. Each container requested one CPU, 1536 MB RAM, and zero GPUs. The local verifier further ran candidate Python with a separate unprivileged UID. [Isolation check](isolation.log) · [Trial rewards, timing, CPU time, and peak RSS](trials.csv)

| Actual Harbor reward | CoRectron-L | ONS | Figure 1 |
| --- | ---: | ---: | ---: |
| Oracle | 1 | 1 | 1 |
| Nop | 0 | 0 | 0 |
| Wrong algorithm | 0 | 0 | 0 |
| Hardcoded or constant output | 0 | 0 | 0 |

The Figure 1 Oracle ran 210 fixed-seed episodes and 2,100,000 decisions. Its verifier elapsed time was 287.1 seconds, including duplex interaction, trusted reference updates, private regret evaluation and statistical checks. The validated best regrets were 6.351419, 15.336033, and 15.403588. The two regret ratios were 0.414150 and 0.412334. The computed verdict was **Verified**. [Fixed-seed results](oracle/figure1/verifier/fixed-seed-results.csv) · [Computed summary](oracle/figure1/verifier/evidence.json)

All ten rows at ONS `c=0.001` differed by more than `1e-8` from the Windows archive. The maximum absolute difference was 2.988445, at seed 4. The three selected means agreed to the reported precision. The verifier checks whether each action maximizes the independent reference prediction under that candidate's history, while reporting historical regret differences separately. An early comparison required near-exact agreement with every Windows row and rejected the Oracle. [Earlier comparison failure](setup/figure1-archive-comparison.json)

Each Oracle used two fresh private seeds. Across the seven coefficients this yielded 14 held-out episodes for CoRectron-L, 14 for ONS, and 42 for Figure 1. Each episode was 160 rounds. All candidate recommendations on these inputs satisfied the reference prediction check. The ONS Oracle exercised active updates and three independent standalone active projections. The Figure 1 summary was also checked against generated tables for all three verdict regimes. [CoRectron-L evidence](oracle/corectron/verifier/evidence.json) · [ONS evidence](oracle/ons/verifier/evidence.json)

All results are deterministic baseline trials with verifier-generated fresh inputs. The user's Codex relay uses API-key authentication, and Harbor resolved its Responses API configuration in an offline check. Live model rollout awaits confirmation of zero incremental cost. The acceptance trials used local Docker and incurred zero additional personal spend.

The archive includes the job and trial logs, the actual Harbor reward files, candidate stderr, verifier outputs, and a compact CSV. Local repository paths and terminal escape sequences were removed during export. Raw host logs remain in the local `work/harbor-delivery` directory. [Archive exporter](../archive_acceptance.py)
