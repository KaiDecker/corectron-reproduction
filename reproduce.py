"""Run the numerical checks, complete formal sweep, and analysis in a new directory."""

import argparse
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    campaign = args.output / "figure1_linear"
    steps = (
        ("validation.log", "src.validate"),
        ("figure1-linear.log", "src.experiment", "formal", "--workers", str(args.workers), "--output", str(campaign)),
        ("figure1-analysis.log", "src.analyze", str(campaign)),
    )
    for log_name, *module_command in steps:
        print(f"Running {module_command[0]} ({log_name})", flush=True)
        with (args.output / log_name).open("w", encoding="utf-8") as handle:
            subprocess.run([sys.executable, "-m", *module_command], check=True,
                           stdout=handle, stderr=subprocess.STDOUT)
    print((campaign / "comparison.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
