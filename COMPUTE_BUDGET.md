# Compute budget

## Estimate before any experimental execution

Personal incremental budget is zero. All work runs on the local Intel Core i5-13400F (10 physical cores, 16 logical processors, about 15.9 GiB RAM). Use one BLAS/OpenMP thread per process and at most four concurrent seed jobs. The v2 paper reports Apple M4, 10 cores, 32 GB RAM, and macOS 26.2. Its runtimes are platform-specific.

| Method | Rounds | Main work | Planning estimate for a single process |
| --- | ---: | --- | ---: |
| CoRectron-L | 700,000 | Top-five and up to one dense 100-dimensional rank-one inverse update per round | 7–42 s |
| ONS | 700,000 | Same rank-one scale, candidate update, and eigendecomposition plus a scalar solve when the candidate is outside the ball | 14–56 s plus projections |
| OGD | 700,000 | Top-five, a 100-element update, and Euclidean clipping | 5–21 s |

These ranges assume roughly 7–80 µs per round excluding Mahalanobis projection, depending on method, and 0.15–1.0 ms per active projection on a 100-by-100 matrix. If all 700,000 ONS rounds projected, that adds about 105–700 single-process seconds. Appendix H suggests projection clusters at low coefficients. Allow up to 20 minutes of elapsed time as a conservative planning envelope before measurement, even if parallel scaling is poor. Round traces need 16.8 MB uncompressed for float64 cumulative regret. Plan for under 0.5 GB output and roughly 1 GB working memory across four processes.

Five standalone timing pilots add at most 50,000 decision rounds. Measured projections and timings will refine the budget before the formal sweep. Algorithm wall time covers recommendation and feedback update, and is distinct from total campaign elapsed time. Process CPU time and projection-only wall time are also logged.

## Measured timing pilot before the formal sweep

On 2026-12-01, all five prespecified configurations ran for 10,000 rounds on seed 0 in one process. The numerical-library check identified both loaded OpenBLAS libraries at one thread. Total elapsed time was 8.876 s. Learner wall time includes the context-to-recommendation and feedback-update path, including the in-memory feedback lookup.

| Method | c | Learner wall s | Active Mahalanobis projections | Projection wall s |
| --- | ---: | ---: | ---: | ---: |
| CoRectron-L | 0.001 | 0.079 | 0 | 0 |
| ONS | 0.001 | 5.824 | 8,591 | 5.322 |
| ONS | 0.01 | 2.586 | 3,824 | 2.312 |
| ONS | 0.1 | 0.133 | 0 | 0 |
| OGD | 1 | 0.061 | 0 | 0 |

The active projections took about 0.61 ms each and represented 89–91% of the learner wall time at the two smallest ONS coefficients. Using these pilot measurements as per-seed estimates, with 0.133 s for each of the five ONS coefficients at or above 0.1 and the measured representative times for other methods, the sequential estimate is about 101 s before output and seed-generation overhead. Four workers imply about 30–100 s elapsed including three batches of seeds, library startup, and contention. The pilot sampled only one seed. Its [log](work/timing-pilot.log) and [timing data](work/timing_pilot/seed_results.csv) are outside the formal result directory.

The Windows per-round CPU timer in the pilot was too coarse to sum meaningfully. The formal runner samples process CPU time over each complete configuration loop, including regret accounting. Per-round learner wall timing remains the runtime metric, and projection-only time remains a subset of it.

## Formal campaign actuals

The 210-run campaign took 38.111 s elapsed with four workers. Summed learner wall time was 118.315 s, including 88.009 s of active ONS projections across workers. The summed round-loop process CPU time was 43.813 s. The campaign performed 124,727 active Mahalanobis projections, all at the two smallest ONS coefficients. [Formal log](results/figure1-linear.log) · [Run metadata](results/figure1_linear/run_metadata.json) · [Per-run data](results/figure1_linear/seed_results.csv)
