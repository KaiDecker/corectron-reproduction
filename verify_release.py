"""Validate the frozen evidence and replay a short prefix in a clean environment."""

import argparse
import hashlib
from pathlib import Path

from src.analyze import compare, load_formal, summarize
from src.experiment import COEFFICIENTS, GRID, METHODS, check_threads, make_learner, run_sequence
from src.linear_env import LinearSequence

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=int, default=250, choices=range(1, 501), metavar="1–500")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    formal = root / "results" / "figure1_linear"
    for filename in ("regret_traces.npz", "seed_results.csv", "run_metadata.json"):
        digest = hashlib.sha256((formal / filename).read_bytes()).hexdigest()
        print(f"SHA-256 {filename} {digest}")
    records, metadata = load_formal(formal)
    for name, digest in metadata["source_sha256"].items():
        assert hashlib.sha256((root / "src" / name).read_bytes()).hexdigest() == digest, name
    summaries = summarize(records)
    selected = {method: min((row for row in summaries if row["method"] == method),
                            key=lambda row: (row["final_regret_mean"], row["coefficient"])) for method in METHODS}
    ratios, _, overlap, verdict = compare(records, selected)
    assert len(records) == 210 and metadata["rounds"] == 2_100_000 and len(COEFFICIENTS) == 7
    assert verdict == "Verified" and not overlap
    expected = {"CoRectron-L": (0.001, "6.351419"), "ONS": (0.1, "15.336033"), "OGD": (1.0, "15.403588")}
    for method, result in selected.items():
        rounded = f"{result['final_regret_mean']:.6f}"
        assert (result["coefficient"], rounded) == expected[method]
        print(f"{method} c={result['coefficient']:g} regret={rounded}")
    print(f"Archive verified: 210 runs, 2100000 decisions, ratios {float(ratios['ONS']):.8f} and {float(ratios['OGD']):.8f}")

    pools = check_threads()
    sequence = LinearSequence(0, args.prefix)
    maximum_error = 0.0
    for method, coefficient in GRID:
        curve, _, _ = run_sequence(sequence, make_learner(method, coefficient))
        reference = records[method, coefficient, 0][1][:args.prefix]
        np.testing.assert_allclose(curve, reference, rtol=0, atol=1e-10)
        maximum_error = max(maximum_error, float(np.max(np.abs(curve - reference))))
    print(f"Clean replay: {len(GRID)} configurations x {args.prefix} seed-0 rounds, max error {maximum_error:.3g}")
    print(f"Numerical libraries at one thread: {len(pools)}")


if __name__ == "__main__":
    main()
