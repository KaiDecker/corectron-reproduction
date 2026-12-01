"""Export Harbor rewards, timings, and sanitized logs after the local acceptance run."""

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import re


BASELINES = ("oracle", "nop", "wrong", "hardcoded")
TASKS = ("corectron", "ons", "figure1")


def seconds(started_at, finished_at):
    return (datetime.fromisoformat(finished_at) - datetime.fromisoformat(started_at)).total_seconds()


def copy_sanitized(source, target):
    contents = source.read_text(encoding="utf-8")
    contents = re.sub(r"(?:[Cc]:[/\\]+Working[/\\]+CoRectron|/mnt/c/Working/CoRectron)", "<repo>", contents)
    contents = re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]", "", contents)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(contents.rstrip("\n") + "\n" if contents else "", encoding="utf-8", newline="\n")


def archive(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    summaries = []
    for baseline in BASELINES:
        job = source / baseline
        trials = sorted(job.glob("*/result.json"))
        if len(trials) != len(TASKS):
            raise ValueError(f"{baseline} has {len(trials)} trial results")
        for name in ("job.log", "result.json", "config.json"):
            copy_sanitized(job / name, destination / baseline / ("job-" + name if name != "job.log" else name))
        copy_sanitized(source / f"{baseline}.console.log", destination / baseline / "console.log")
        for result_path in trials:
            trial = result_path.parent
            result = json.loads(result_path.read_text(encoding="utf-8"))
            evidence = json.loads((trial / "verifier" / "evidence.json").read_text(encoding="utf-8"))
            reward = result["verifier_result"]["rewards"]["reward"]
            assert reward == evidence["reward"] == int(baseline == "oracle"), (baseline, evidence)
            assert result["exception_info"] is None and result["verifier_environment_mode"] == "separate"
            for file in (result_path, trial / "trial.log", *(trial / "agent").glob("*.txt"),
                         *(trial / "verifier").glob("*")):
                if file.is_file():
                    copy_sanitized(file, destination / baseline / evidence["task"] / file.relative_to(trial))
            summaries.append(dict(baseline=baseline, task=evidence["task"], trial=result["trial_name"],
                                  reward=reward, trial_wall_seconds=round(seconds(result["started_at"], result["finished_at"]), 3),
                                  verifier_wall_seconds=round(evidence["elapsed_seconds"], 3),
                                  verifier_cpu_seconds=round(evidence["verifier_cpu_seconds"], 3),
                                  candidate_cpu_seconds=round(evidence["candidate_cpu_seconds"], 3),
                                  verifier_peak_rss_kib=evidence["verifier_peak_rss_kib"],
                                  candidate_peak_rss_kib=evidence["candidate_peak_rss_kib"],
                                  held_out_episodes=evidence.get("held_out", {}).get("episodes", 0),
                                  reason=evidence.get("reason", "")))
    assert {(row["baseline"], row["task"]) for row in summaries} == {(b, t) for b in BASELINES for t in TASKS}
    with (destination / "trials.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=summaries[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(summaries)
    print(f"Exported {len(summaries)} Harbor trials to {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    archive(args.campaign, args.output)
