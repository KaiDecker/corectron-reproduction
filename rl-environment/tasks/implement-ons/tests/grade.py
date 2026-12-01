"""Private Harbor verifier. Only a restricted child imports submitted Python."""

from contextlib import contextmanager
import csv
import itertools
import json
import os
from pathlib import Path
import resource
import secrets
import select
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from time import perf_counter

import numpy as np
from numpy.testing import assert_allclose
from scipy.stats import t

from release_model.linear_env import D, N, P, LinearSequence, select_action
from release_model.learners import CoRectron, OGD, ONS

TESTS = Path(__file__).resolve().parent
LOGS = Path("/logs/verifier")
SUBMISSION = Path("/app/submission/policy.py")
METHODS = ("CoRectron-L", "ONS", "OGD")
COEFFICIENTS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0)
GRID = list(itertools.product(METHODS, COEFFICIENTS))
SCALE = 1 / np.sqrt(N)
WORKER_UID = 65534


class Rejected(Exception):
    """Participant code or results failed a scientific check."""


class Worker:
    def __init__(self, process):
        self.process = process

    def request(self, operation, **data):
        try:
            self.process.stdin.write(json.dumps(dict(operation=operation, **data), separators=(",", ":")).encode() + b"\n")
            self.process.stdin.flush()
            if not select.select([self.process.stdout], [], [], 12)[0]:
                raise Rejected(f"No response to {operation} within 12 seconds")
            line = self.process.stdout.readline(1_000_001)
            if not line.endswith(b"\n"):
                raise Rejected(f"Missing or oversized response to {operation}")
            return json.loads(line)
        except (BrokenPipeError, ValueError) as exc:
            raise Rejected(f"Submission could not answer {operation}") from exc


@contextmanager
def isolated_worker(policy_path):
    if not policy_path.exists():
        raise Rejected("Missing /app/submission/policy.py")
    if not stat.S_ISREG(policy_path.lstat().st_mode) or policy_path.stat().st_size > 256_000:
        raise Rejected("Expected a regular policy.py of at most 256 KB")
    with tempfile.TemporaryDirectory() as directory, (LOGS / "candidate-stderr.log").open("wb") as stderr:
        root = Path(directory)
        for name in ("bridge.py", "contract.py"):
            shutil.copyfile(TESTS / name, root / name)
        shutil.copyfile(policy_path, root / "policy.py")
        root.chmod(0o555)
        for path in root.iterdir():
            path.chmod(0o444)
        # No inherited credentials, working paths, seed arguments, or writable verifier files.
        environ = dict(PATH="/usr/local/bin:/usr/bin:/bin", OPENBLAS_NUM_THREADS="1",
                       OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", TMPDIR="/tmp")
        process = subprocess.Popen([sys.executable, "-IBu", str(root / "bridge.py")],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr,
                                   cwd=root, env=environ, user=WORKER_UID, group=WORKER_UID,
                                   extra_groups=[], start_new_session=True)
        try:
            yield Worker(process)
        finally:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            process.stdin.close()
            process.stdout.close()
            root.chmod(0o755)


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def close(actual, expected, label, tolerance=3e-9):
    try:
        assert_allclose(actual, expected, rtol=tolerance, atol=tolerance, equal_nan=False)
    except (AssertionError, TypeError, ValueError) as exc:
        raise Rejected(label) from exc


def independent_projection(metric, point):
    """Cholesky-free direct KKT solves and bisection, independent of the release eigensolver."""
    if np.linalg.norm(point) <= 1:
        return point
    rhs = metric @ point
    identity = np.eye(len(point))
    lo, hi = 0.0, np.linalg.norm(rhs)
    for _ in range(54):
        mid = (lo + hi) / 2
        fit = np.linalg.solve(metric + mid * identity, rhs)
        if np.linalg.norm(fit) > 1:
            lo = mid
        else:
            hi = mid
    return np.linalg.solve(metric + hi * identity, rhs)


def updates(worker, method, rng):
    active = 0
    for coefficient in (0.001, 0.1, 10.0):
        require(worker.request("configure", grid=[[method, coefficient]]) == "ready", "Configuration failed")
        curvature = 100 * coefficient * np.eye(D)
        cumulative = weight = np.zeros(D)
        for index in range(22):
            gradient = rng.normal(size=D)
            gradient *= (0.9 if index % 2 else 0.2) / np.linalg.norm(gradient)
            if index % 7 == 3:
                gradient.fill(0)
            if method == "CoRectron-L":
                cumulative = cumulative + gradient
                curvature += np.outer(gradient, gradient)
                weight = np.linalg.solve(curvature, -cumulative)
            elif method == "ONS":
                scaled = 0.1 * gradient
                curvature += np.outer(scaled, scaled)
                point = weight - 2 * np.linalg.solve(curvature, scaled)
                active += int(np.linalg.norm(point) > 1)
                weight = independent_projection(curvature, point)
            else:
                point = weight - 0.02 * gradient / coefficient
                weight = point / max(1.0, np.linalg.norm(point))
            close(worker.request("update", gradient=gradient.tolist()), weight, f"{method} update disagrees with the independent solve")
    return active


def projections(worker, rng):
    active = 0
    for dimension in (3, 9, D):
        basis, _ = np.linalg.qr(rng.normal(size=(dimension, dimension)))
        metric = (basis * np.geomspace(0.1, 35.0, dimension)) @ basis.T
        direction = rng.normal(size=dimension)
        direction /= np.linalg.norm(direction)
        for scale in (0.5, 2.4):
            point = scale * direction
            result = worker.request("project", metric=metric.tolist(), point=point.tolist())
            close(result, independent_projection(metric, point), "Mahalanobis projection disagrees with the independent constrained solve")
            if scale > 1:
                require(np.linalg.norm(np.asarray(result) - direction) > 1e-3,
                        "Active non-isotropic case behaved as Euclidean clipping")
                active += 1
    return active


def reference(method, coefficient):
    if method == "CoRectron-L":
        return CoRectron(100 * coefficient)
    if method == "ONS":
        return ONS(100 * coefficient)
    return OGD(0.02 / coefficient)


def evaluate(worker, grid, horizon, seeds, check_reference):
    rows = []
    for seed in seeds:
        sequence = LinearSequence(seed, horizon)
        require(worker.request("configure", grid=grid) == "ready", "Could not initialize grid")
        learners = [reference(*entry) for entry in grid] if check_reference else []
        feedback = None
        total = np.zeros(len(grid))
        for index in range(horizon):
            context = sequence.context(index)
            actions = worker.request("round", context=context.tolist(), feedback=feedback)
            require(isinstance(actions, list) and len(actions) == len(grid), "Wrong number of recommended actions")
            expert = sequence.feedback(index)
            feedback = np.flatnonzero(expert).tolist()
            for column, items in enumerate(actions):
                require(isinstance(items, list) and len(items) == 5 and
                        all(type(item) is int and 0 <= item < N for item in items) and len(set(items)) == 5,
                        "Recommendation is outside 10-choose-5")
                action = np.zeros(N)
                action[items] = SCALE
                if learners:
                    learner = learners[column]
                    scores = learner.weight.reshape(N, P) @ context
                    expected = select_action(scores)
                    require(scores @ (expected - action) <= 1e-10,
                            "Action is suboptimal under the independent reference prediction")
                    # Equal-scoring choices can lead to different valid histories.
                    learner.update(context, action, expert)
                total[column] += sequence.regret(index, action)
        require(worker.request("round", context=None, feedback=feedback) == "complete", "Terminal feedback failed")
        rows.extend(dict(method=method, coefficient=c, seed=seed, rounds=horizon, final_regret=float(regret))
                    for (method, c), regret in zip(grid, total, strict=True))
    return rows


def expected_summary(rows):
    methods = {}
    for method in METHODS:
        statistics = []
        for coefficient in COEFFICIENTS:
            values = [row["final_regret"] for row in rows if row["method"] == method and row["coefficient"] == coefficient]
            count = len(values)
            mean = np.mean(values)
            margin = t.ppf(0.975, count - 1) * np.std(values, ddof=1) / np.sqrt(count)
            statistics.append(dict(coefficient=coefficient, mean=float(mean), ci95=[float(mean - margin), float(mean + margin)]))
        selected = min(statistics, key=lambda row: (row["mean"], row["coefficient"]))
        methods[method] = dict(grid=statistics, best=selected)
    core = methods["CoRectron-L"]["best"]
    ons = methods["ONS"]["best"]
    ratios = {name: core["mean"] / methods[name]["best"]["mean"] for name in METHODS[1:]}
    overlap = min(core["ci95"][1], ons["ci95"][1]) >= max(core["ci95"][0], ons["ci95"][0])
    largest_ratio = max(ratios.values())
    verdict = "Falsified" if largest_ratio > 0.6 or overlap else "Verified" if largest_ratio < 0.5 else "Inconclusive"
    return dict(methods=methods, ratios=ratios, verdict=verdict)


def compare_summary(actual, expected):
    if isinstance(expected, dict):
        require(isinstance(actual, dict) and actual.keys() == expected.keys(), "Summary has incorrect keys")
        for key, value in expected.items():
            compare_summary(actual[key], value)
    elif isinstance(expected, list):
        require(isinstance(actual, list) and len(actual) == len(expected), "Summary list has incorrect size")
        for actual_item, expected_item in zip(actual, expected, strict=True):
            compare_summary(actual_item, expected_item)
    elif isinstance(expected, str):
        require(actual == expected, "Verdict is inconsistent with the measured inputs and rule")
    else:
        close(actual, expected, "Summary statistic disagrees with independently aggregated rows", tolerance=1e-10)


def challenge_statistics(worker, rng):
    # Several regime changes prevent a constant verdict from passing the task.
    for ratio in (0.37, 0.55, 0.81):
        rows = []
        best = rng.integers(0, len(COEFFICIENTS), size=len(METHODS))
        for (method, c), base in itertools.product(GRID, range(10)):
            index = METHODS.index(method)
            gap = 0.42 * abs(COEFFICIENTS.index(c) - best[index])
            regret = 20 * (ratio if index == 0 else 1) + gap + rng.uniform(-0.08, 0.08)
            rows.append(dict(method=method, coefficient=c, seed=base, rounds=10_000, final_regret=regret))
        rng.shuffle(rows)
        compare_summary(worker.request("summary", rows=rows), expected_summary(rows))


def compare_archive(rows):
    with (TESTS / "seed_results.csv").open() as source:
        archived = {(row["method"], float(row["coefficient"]), int(row["seed"])): float(row["final_regret"])
                    for row in csv.DictReader(source)}
    require(len(rows) == len(archived) == 210, "Formal sweep has incomplete coverage")
    return max(abs(row["final_regret"] - archived[row["method"], row["coefficient"], row["seed"]]) for row in rows)


def grade(task, worker, evidence):
    rng = np.random.default_rng(secrets.randbits(128))
    held_out = [secrets.randbits(127) + 10 for _ in range(2)]
    methods = METHODS if task == "figure1" else ("ONS",) if task == "ons" else ("CoRectron-L",)
    if task == "figure1":
        expected_design = dict(methods=list(METHODS), coefficients=list(COEFFICIENTS), seeds=list(range(10)),
                               rounds=10_000, n=10, p=10, m=5, feedback="optimal-action")
        require(worker.request("design") == expected_design, "Design does not match the fixed Figure 1 protocol")
        challenge_statistics(worker, rng)
        evidence["summary_challenge_cases"] = 3
    for method in methods:
        evidence[method + "_active_update_projections"] = updates(worker, method, rng)
    if "ONS" in methods:
        evidence["standalone_active_projections"] = projections(worker, rng)
        require(evidence["ONS_active_update_projections"] > 0, "No forced active update was exercised")
    grid = [entry for entry in GRID if entry[0] in methods]
    held = evaluate(worker, grid, 160, held_out, check_reference=True)
    evidence["held_out"] = dict(episodes=len(held), rounds=160, action_agreement=1.0)
    if task == "figure1":
        rows = evaluate(worker, GRID, 10_000, range(10), check_reference=True)
        archive_difference = compare_archive(rows)
        summary = expected_summary(rows)
        compare_summary(worker.request("summary", rows=rows), summary)
        evidence["fixed_seed"] = dict(runs=len(rows), decisions=2_100_000, summary=summary,
                                      max_absolute_seed_difference_from_archive=archive_difference)
        with (LOGS / "fixed-seed-results.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)


def main():
    start = perf_counter()
    LOGS.mkdir(parents=True, exist_ok=True)
    task = (TESTS / "task-kind").read_text().strip()
    reward = 0
    evidence = {"task": task}
    try:
        with isolated_worker(SUBMISSION) as worker:
            grade(task, worker, evidence)
        reward = 1
        evidence["status"] = "passed"
    except Rejected as exc:
        evidence.update(status="rejected", reason=str(exc))
    finally:
        own = resource.getrusage(resource.RUSAGE_SELF)
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        evidence.update(reward=reward, elapsed_seconds=perf_counter() - start,
                        verifier_cpu_seconds=own.ru_utime + own.ru_stime,
                        candidate_cpu_seconds=children.ru_utime + children.ru_stime,
                        verifier_peak_rss_kib=own.ru_maxrss, candidate_peak_rss_kib=children.ru_maxrss)
        (LOGS / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
        (LOGS / "reward.txt").write_text(f"{reward}\n")
        print(f"{task}: {evidence.get('status', 'verifier error')}, reward={reward}", flush=True)


if __name__ == "__main__":
    main()
