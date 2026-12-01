"""Validate the formal outputs and regenerate the Figure 1 analysis and plots."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path

from .experiment import COEFFICIENTS, HORIZON, METHODS, SEEDS

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t

PAPER = {"CoRectron-L": 6.351, "ONS": 15.34, "OGD": 15.40}
COLORS = {"CoRectron-L": "#007a74", "ONS": "#3656a0", "OGD": "#a94719"}
MARKERS = {"CoRectron-L": "o", "ONS": "s", "OGD": "^"}


def interval(values):
    mean = np.mean(values, axis=0)
    sd = np.std(values, axis=0, ddof=1)
    margin = t.ppf(0.975, len(values) - 1) * sd / np.sqrt(len(values))
    return mean, sd, mean - margin, mean + margin


def dump_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def load_formal(path):
    with (path / "seed_results.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    metadata = json.loads((path / "run_metadata.json").read_text(encoding="utf-8"))
    keys = [(row["method"], float(row["coefficient"]), int(row["seed"])) for row in rows]
    expected = set(product(METHODS, COEFFICIENTS, SEEDS))
    assert len(keys) == len(expected) and set(keys) == expected
    assert all(int(row["rounds"]) == HORIZON for row in rows)
    assert metadata["stage"] == "formal" and metadata["runs"] == len(expected)
    assert metadata["rounds"] == len(expected) * HORIZON
    assert all(value == "1" for value in metadata["thread_environment"].values())
    assert set(detail["seed"] for detail in metadata["seeds"]) == set(SEEDS)
    for detail in metadata["seeds"]:
        assert detail["numerical_pools"] and all(pool["num_threads"] == 1 for pool in detail["numerical_pools"])
    fingerprints = [{row["input_sha256"] for key, row in zip(keys, rows) if key[2] == seed} for seed in SEEDS]
    assert all(len(group) == 1 for group in fingerprints)
    assert len(set.union(*fingerprints)) == len(SEEDS)
    with np.load(path / "regret_traces.npz", allow_pickle=False) as archive:
        assert keys == list(zip(archive["method"], archive["coefficient"], archive["seed"]))
        curves = archive["cumulative_regret"]
    assert curves.shape == (len(expected), HORIZON) and np.isfinite(curves).all()
    assert np.all(curves[:, 0] >= 0.0) and np.all(np.diff(curves, axis=1) >= -1e-12)
    np.testing.assert_array_equal(curves[:, -1], [float(row["final_regret"]) for row in rows])
    assert all(0 <= int(row["mahalanobis_projections"]) <= HORIZON for row in rows)
    assert all(0.0 <= float(row["mahalanobis_wall_seconds"]) <= float(row["learner_wall_seconds"]) for row in rows)
    assert all(int(row["mahalanobis_projections"]) == 0 for row in rows if row["method"] != "ONS")
    return dict(zip(keys, zip(rows, curves))), metadata


def summarize(records):
    summary = []
    for method, coefficient in product(METHODS, COEFFICIENTS):
        rows = [records[method, coefficient, seed][0] for seed in SEEDS]
        mean, sd, low, high = interval([float(row["final_regret"]) for row in rows])
        summary.append(dict(method=method, coefficient=coefficient, seeds=len(rows),
                            final_regret_mean=mean, final_regret_sd=sd, ci95_low=low, ci95_high=high,
                            mean_wall_seconds=np.mean([float(row["learner_wall_seconds"]) for row in rows]),
                            mean_projections=np.mean([int(row["mahalanobis_projections"]) for row in rows]),
                            mean_projection_seconds=np.mean([float(row["mahalanobis_wall_seconds"]) for row in rows])))
    return summary


def compare(records, selected):
    reference = selected["CoRectron-L"]
    core = np.array([float(records["CoRectron-L", reference["coefficient"], seed][0]["final_regret"]) for seed in SEEDS])
    ratios, paired = {}, []
    for baseline in ("ONS", "OGD"):
        entry = selected[baseline]
        values = np.array([float(records[baseline, entry["coefficient"], seed][0]["final_regret"]) for seed in SEEDS])
        ratios[baseline] = reference["final_regret_mean"] / entry["final_regret_mean"]
        for scale in (1.0, 0.5):
            differences = core - scale * values
            mean, sd, low, high = interval(differences)
            paired.append(dict(baseline=baseline, baseline_scale=scale, seeds=len(SEEDS), mean_difference=mean,
                               sample_sd=sd, ci95_low=low, ci95_high=high,
                               corectron_lower_count=int(np.sum(differences < 0))))
    ons = selected["ONS"]
    overlap = bool(max(reference["ci95_low"], ons["ci95_low"]) <= min(reference["ci95_high"], ons["ci95_high"]))
    if max(ratios.values()) > 0.6 or overlap:
        verdict = "Falsified"
    elif max(ratios.values()) < 0.5:
        verdict = "Verified"
    else:
        verdict = "Inconclusive"
    return ratios, paired, overlap, verdict


def style_axes(axis):
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", linewidth=0.7, color="#dbe1e8")
    axis.set_axisbelow(True)


def plot_sweep(path, summary, selected):
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.1), layout="constrained")
    for method in METHODS:
        rows = [row for row in summary if row["method"] == method]
        mean = np.array([row["final_regret_mean"] for row in rows])
        bounds = np.array([[row["ci95_low"] for row in rows], [row["ci95_high"] for row in rows]])
        color, marker = COLORS[method], MARKERS[method]
        axes[0].errorbar(COEFFICIENTS, mean, yerr=[mean - bounds[0], bounds[1] - mean],
                         color=color, marker=marker, capsize=3, label=method, linewidth=1.5)
        axes[0].scatter(selected[method]["coefficient"], selected[method]["final_regret_mean"],
                        s=135, facecolors="none", edgecolors=color, zorder=3)
        axes[1].plot(COEFFICIENTS, [row["mean_wall_seconds"] for row in rows], color=color, marker=marker)
        if method == "ONS":
            axes[2].plot(COEFFICIENTS, [row["mean_projections"] for row in rows], color=color, marker=marker)
    for axis, title, ylabel in zip(axes, ("Final regret", "Learner runtime", "ONS projections"),
                                    ("Cumulative regret at 10,000 rounds", "Wall time per run (s)", "Active projections per run")):
        style_axes(axis)
        axis.set_xscale("log")
        axis.set(xlabel="Coefficient c", ylabel=ylabel, title=title, xticks=COEFFICIENTS)
        axis.set_xticklabels([f"{value:g}" for value in COEFFICIENTS], fontsize=8)
    axes[0].set_yscale("log")
    axes[1].set_yscale("log")
    axes[2].set_ylim(-200, 10_000)
    axes[0].legend(loc="upper right", frameon=False, fontsize=9)
    fig.suptitle("Linear 10-choose-5 recommendation | 10 seeds per coefficient", fontsize=15, fontweight="bold")
    fig.savefig(path / "coefficient_sweep.png", dpi=180, facecolor="white")
    plt.close(fig)


def plot_convergence(path, records, selected):
    fig, axis = plt.subplots(figsize=(8.6, 4.7), layout="constrained")
    rounds = np.arange(HORIZON + 1)
    for method, best in selected.items():
        coefficient = best["coefficient"]
        curves = np.stack([records[method, coefficient, seed][1] for seed in SEEDS])
        mean, _, low, high = interval(np.pad(curves, ((0, 0), (1, 0))))
        axis.plot(rounds, mean, color=COLORS[method], label=f"{method} (c={coefficient:g})", linewidth=2)
        axis.fill_between(rounds, low, high, color=COLORS[method], alpha=0.16, linewidth=0)
    style_axes(axis)
    axis.set(xlim=(0, HORIZON), ylim=(0, None), xlabel="Decision round", ylabel="Cumulative regret",
             title="Regret at each method’s best sweep coefficient")
    axis.legend(loc="lower right", frameon=False)
    axis.text(0.02, 0.96, "10-seed means and pointwise 95% Student-t intervals",
              transform=axis.transAxes, va="top", fontsize=9, color="#435163")
    fig.savefig(path / "convergence.png", dpi=180, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_dir", type=Path)
    args = parser.parse_args()
    path = args.result_dir
    records, metadata = load_formal(path)
    summary = summarize(records)
    selected = {method: min((row for row in summary if row["method"] == method),
                            key=lambda row: (row["final_regret_mean"], row["coefficient"])) for method in METHODS}
    ratios, paired, overlap, verdict = compare(records, selected)
    dump_csv(path / "coefficient_summary.csv", summary)
    dump_csv(path / "paired_statistics.csv", paired)
    result = dict(verdict=verdict, runs=metadata["runs"], rounds=metadata["rounds"],
                  campaign_elapsed_seconds=metadata["campaign_elapsed_seconds"],
                  paper_final_regret=PAPER, best=selected, corectron_to_baseline_ratios=ratios,
                  corectron_ons_ci_overlap=overlap, paired=paired)
    (path / "comparison.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    plot_sweep(path, summary, selected)
    plot_convergence(path, records, selected)
    print(f"Validated {len(records)} runs and {metadata['rounds']} rounds with ten shared input hashes.")
    for method, best in selected.items():
        print(f"{method}: c={best['coefficient']:g}, mean={best['final_regret_mean']:.9f} "
              f"95% CI=[{best['ci95_low']:.6f}, {best['ci95_high']:.6f}]")
    print(f"Verdict={verdict}; ratios={ratios}; CoRectron-L/ONS CI overlap={overlap}")


if __name__ == "__main__":
    main()
