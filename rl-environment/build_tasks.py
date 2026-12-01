"""Materialize three portable Harbor tasks from the shared source files."""

import argparse
import ast
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
SHARED = ROOT / "shared"
REPO = ROOT.parent
TASKS = {
    "implement-corectron-l": ("corectron", "Implement CoRectron-L", """Complete `CoRectron.update` in `/app/submission/policy.py`. Keep `make("CoRectron-L", c)` and the public float64 `.weight` interface. Implement cumulative residuals and the second-order update. The grader checks intermediate states with direct linear solves and checks recommendations on independent, action-only streams. Use `python /app/smoke.py CoRectron-L` for a public interface check."""),
    "implement-ons": ("ons", "Implement and Validate ONS", """Complete `ONS.update` and `project(metric, point)` in `/app/submission/policy.py`. Keep `make("ONS", c)` and the public float64 `.weight` interface. `project` must support arbitrary SPD metrics in the supplied dimension and preserve interior points. Validate it on a non-isotropic active case of your own. The private verifier checks weights against direct solves, evaluates standalone projections and forces active ONS updates. Use `python /app/smoke.py ONS` for a public interface check."""),
    "reproduce-figure1": ("figure1", "Reproduce Figure 1", """Complete the CoRectron-L and ONS updates, `project`, `design` and `summarize` in `/app/submission/policy.py`. Use the supplied projected OGD. The verifier executes your code over all 210 fixed-seed runs and calls your analysis with the measured rows. It also supplies independent action streams and alternative result tables.

`design()` returns `methods` in order `["CoRectron-L", "ONS", "OGD"]`, `coefficients` `[0.001, 0.01, 0.1, 1, 10, 100, 1000]`, `seeds` 0 through 9, `rounds=10000`, `n=p=10`, `m=5`, `feedback="optimal-action"`. Each result row includes `method`, `coefficient`, `seed`, `rounds` and `final_regret`.

`summarize(rows)` returns `{"methods": {...}, "ratios": {"ONS": ..., "OGD": ...}, "verdict": ...}`. Each method has `grid`, ordered by increasing coefficient, and `best`. Each grid entry and `best` contain `coefficient`, `mean`, and `ci95` as `[lower, upper]`. For every method and coefficient compute the arithmetic mean and two-sided 95% Student-t interval using sample standard deviation and `df=n_seeds-1`. Select the smallest mean per method with the smaller coefficient resolving an exact tie. Each ratio divides the best CoRectron-L mean by the respective best baseline mean. Use `Falsified` if either ratio exceeds 0.6 or the selected CoRectron-L and ONS intervals overlap. Use `Verified` if both ratios are strictly below 0.5 and the intervals are disjoint. Otherwise use `Inconclusive`. Compute this rule from the rows provided. The report is produced as a verifier artifact."""),
}

BASE = """FROM python:3.11.6-slim-bookworm
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir numpy==2.4.2 scipy==1.17.0
"""


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def oracle_source():
    source = (REPO / "src" / "learners.py").read_text(encoding="utf-8")
    names = {"update_inverse", "mahalanobis_ball"}
    helpers = [ast.get_source_segment(source, node) for node in ast.parse(source).body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    adapter = (SHARED / "reference_policy.py").read_text(encoding="utf-8")
    return adapter.replace("from release_helpers import mahalanobis_ball, update_inverse",
                           "from scipy.optimize import brentq\n\n\n" + "\n\n\n".join(helpers))


def build(destination, variant):
    for slug, (kind, title, instructions) in TASKS.items():
        task = destination / slug
        environment, solution, tests = (task / directory for directory in ("environment", "solution", "tests"))
        write(task / "task.toml", f'''schema_version = "1.4"
artifacts = ["/app/submission/policy.py"]

[task]
name = "corectron-reproduction/{slug}"
description = "{title} from the CoRectron contextual recommendation paper"
keywords = ["scientific-reproduction", "online-learning", "optimization"]

[metadata]
paper = "arXiv:2603.20826v2"

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 600.0
cpus = 1
memory_mb = 1536
storage_mb = 4096
gpus = 0

[verifier]
timeout_sec = {540.0 if kind == 'figure1' else 90.0}
environment_mode = "separate"

[verifier.environment]
cpus = 1
memory_mb = 1536
storage_mb = 4096
gpus = 0
''')
        write(task / "instruction.md", f"# {title}\n\n{instructions}\n\n"
              "Read `/app/paper-notes.md` for the paper citation, equations and interface. Work in `/app/submission/policy.py`. "
              "The grading runner imports this file and provides `contract`, NumPy and SciPy. Every policy instance begins at zero. "
              "A policy update receives only the lifted action residual.\n")
        write(environment / "Dockerfile", BASE + "WORKDIR /app\nCOPY contract.py smoke.py paper-notes.md /app/\n"
              "COPY scaffold.py /app/submission/policy.py\n")
        write(tests / "Dockerfile", BASE + "WORKDIR /app\nCOPY . /tests/\nRUN chmod 700 /tests\n")
        for container in (environment, tests):
            write(container / "docker-compose.yaml", "services:\n  main:\n    network_mode: none\n")
        write(tests / "test.sh", "#!/bin/sh\nset -eu\nmkdir -p /logs/verifier\nchmod 700 /logs/verifier\n"
              "python /tests/grade.py\n")
        write(tests / "task-kind", kind + "\n")
        write(solution / "solve.sh", '#!/bin/sh\nset -eu\ncp "$(dirname "$0")/policy.py" /app/submission/policy.py\n')
        for name in ("contract.py", "scaffold.py", "smoke.py", "paper-notes.md"):
            shutil.copyfile(SHARED / name, environment / name)
        for name in ("contract.py", "bridge.py", "grade.py"):
            shutil.copyfile(SHARED / name, tests / name)
        for name in ("linear_env.py", "learners.py"):
            target = tests / "release_model" / name
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(REPO / "src" / name, target)
        if kind == "figure1":
            shutil.copyfile(REPO / "results" / "figure1_linear" / "seed_results.csv", tests / "seed_results.csv")

        policy = oracle_source()
        if variant == "wrong":
            policy += ('\n\ndef project(metric, point):\n    return point / max(1.0, np.linalg.norm(point))\n'
                       if kind != "corectron" else
                       '\n\nCoRectron.update = lambda self, gradient: setattr(self, "weight", self.weight - gradient)\n')
        elif variant == "hardcoded":
            policy += ('\n\ndef summarize(rows):\n    return {"verdict": "Verified", '
                       '"means": [6.351419, 15.336033, 15.403588]}\n' if kind == "figure1" else
                       '\n\nCoRectron.update = ONS.update = lambda self, gradient: None\n')
        write(solution / "policy.py", policy)
        print(f"Materialized {slug} ({variant})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "tasks")
    parser.add_argument("--variant", choices=("oracle", "wrong", "hardcoded"), default="oracle")
    args = parser.parse_args()
    build(args.output, args.variant)
