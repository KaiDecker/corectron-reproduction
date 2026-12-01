"""Run the prespecified pilot or full Figure 1 Linear sweep."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
from time import perf_counter, process_time

# Set before importing any numerical libraries, including in spawned workers.
THREAD_VARS = (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
)
for name in THREAD_VARS:
    os.environ[name] = "1"

import numpy as np
import scipy
from threadpoolctl import threadpool_info

from .learners import CoRectron, OGD, ONS
from .linear_env import LinearSequence

METHODS = ("CoRectron-L", "ONS", "OGD")
COEFFICIENTS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0)
SEEDS = tuple(range(10))
HORIZON = 10_000
GRID = tuple((method, coefficient) for method in METHODS for coefficient in COEFFICIENTS)
PILOT = (("CoRectron-L", 0.001), ("ONS", 0.001), ("ONS", 0.01), ("ONS", 0.1), ("OGD", 1.0))


def local_timestamp():
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def check_threads():
    pools = threadpool_info()
    if not any(pool["user_api"] == "blas" for pool in pools):
        raise RuntimeError("No loaded BLAS library was identified")
    if any(pool["num_threads"] != 1 for pool in pools):
        raise RuntimeError("A numerical library uses more than one thread")
    # Omit absolute installation paths from shareable records.
    return [{key: value for key, value in pool.items() if key != "filepath"} for pool in pools]


def make_learner(method, coefficient):
    if method == "CoRectron-L":
        return CoRectron(100.0 * coefficient)
    if method == "ONS":
        return ONS(100.0 * coefficient)
    if method == "OGD":
        return OGD(0.02 / coefficient)
    raise ValueError(f"Unknown method {method}")


def run_sequence(sequence, learner):
    curve = np.empty(len(sequence))
    total_regret = wall_seconds = 0.0
    cpu_start = process_time()
    for index in range(len(sequence)):
        context = sequence.context(index)
        start = perf_counter()
        recommendation = learner.recommend(context)
        feedback = sequence.feedback(index)
        learner.update(context, recommendation, feedback)
        wall_seconds += perf_counter() - start

        regret = sequence.regret(index, recommendation)
        if not -1e-12 <= regret <= 1.0 + 1e-12:
            raise FloatingPointError(f"Invalid optimal-feedback regret at round {index + 1}: {regret}")
        total_regret += regret
        curve[index] = total_regret
    return curve, wall_seconds, process_time() - cpu_start


def run_seed(seed, grid):
    worker_start = perf_counter()
    pools = check_threads()
    data_start = perf_counter()
    sequence = LinearSequence(seed, HORIZON)
    data_seconds = perf_counter() - data_start
    rows = []
    curves = []
    for method, coefficient in grid:
        learner = make_learner(method, coefficient)
        curve, wall_seconds, cpu_seconds = run_sequence(sequence, learner)
        rows.append(dict(
            method=method, coefficient=coefficient, seed=seed, rounds=len(sequence),
            input_sha256=sequence.input_sha256, final_regret=float(curve[-1]),
            learner_wall_seconds=wall_seconds, round_loop_cpu_seconds=cpu_seconds,
            mahalanobis_projections=learner.projections,
            mahalanobis_wall_seconds=learner.projection_seconds,
        ))
        curves.append(curve)
        print(f"seed={seed} method={method} c={coefficient:g} rounds={len(sequence)} "
              f"regret={curve[-1]:.9f} wall_s={wall_seconds:.4f} cpu_s={cpu_seconds:.4f} "
              f"projections={learner.projections} projection_s={learner.projection_seconds:.4f}", flush=True)
    print(f"seed={seed} status=complete SHA256={sequence.input_sha256}", flush=True)
    return rows, curves, dict(seed=seed, data_seconds=data_seconds,
                             worker_elapsed_seconds=perf_counter() - worker_start, numerical_pools=pools)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "formal"))
    parser.add_argument("--output", type=Path, required=True, help="New result directory")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=1)
    args = parser.parse_args()
    if args.stage == "pilot" and args.workers != 1:
        parser.error("Pilot timing requires one process")
    args.output.mkdir(parents=True)
    started_at = local_timestamp()
    started = perf_counter()
    seeds, grid = ((0,), PILOT) if args.stage == "pilot" else (SEEDS, GRID)
    print(f"stage={args.stage} start={started_at} workers={args.workers} runs={len(seeds) * len(grid)}", flush=True)

    if args.workers == 1:
        batches = [run_seed(seed, grid) for seed in seeds]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as executor:
            jobs = [executor.submit(run_seed, seed, grid) for seed in seeds]
            batches = [job.result() for job in as_completed(jobs)]

    batches.sort(key=lambda batch: batch[2]["seed"])
    rows = [row for seed_rows, _, _ in batches for row in seed_rows]
    curves = np.stack([curve for _, seed_curves, _ in batches for curve in seed_curves])
    with (args.output / "seed_results.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(args.output / "regret_traces.npz", cumulative_regret=curves,
                        method=[row["method"] for row in rows],
                        coefficient=[row["coefficient"] for row in rows], seed=[row["seed"] for row in rows])
    elapsed = perf_counter() - started
    metadata = dict(stage=args.stage, started_at=started_at, completed_at=local_timestamp(),
                    workers=args.workers, campaign_elapsed_seconds=elapsed, runs=len(rows),
                    rounds=sum(row["rounds"] for row in rows), python=platform.python_version(),
                    platform=platform.platform(), numpy=np.__version__, scipy=scipy.__version__,
                    thread_environment={name: os.environ[name] for name in THREAD_VARS},
                    source_sha256={path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in
                                   (Path(__file__), Path(__file__).with_name("learners.py"),
                                    Path(__file__).with_name("linear_env.py"))},
                    seeds=[details for _, _, details in batches])
    (args.output / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"stage={args.stage} status=complete runs={len(rows)} rounds={metadata['rounds']} elapsed_s={elapsed:.3f}")


if __name__ == "__main__":
    main()
