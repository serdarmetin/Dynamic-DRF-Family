#!/usr/bin/env python3
"""Create summary tables and figures from the four native C output files."""
import argparse
import csv
import json
import statistics
from pathlib import Path

RUN_FILES = (
    ("DRF", "drf.jsonl"),
    ("RDRF", "rdrf.jsonl"),
    ("DPDRF, 0% reserve", "dpdrf_reserve_0.jsonl"),
    ("DPDRF, 7.5% reserve", "dpdrf_reserve_7p5.jsonl"),
)


def read_jsonl(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="controller output directory")
    parser.add_argument("--output", type=Path, help="analysis directory; defaults to results/analysis")
    args = parser.parse_args()
    output = args.output or args.results / "analysis"
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((args.results / "manifest.json").read_text())
    summaries, user_rows, plots = [], [], []

    for run_info in manifest["runs"]:
        run_dir = args.results / run_info["directory"]
        workload = json.loads((run_dir / "workload.json").read_text())
        capacities = [float(value) for value in workload["capacities"]]
        for label, filename in RUN_FILES:
            trace_path = run_dir / filename
            if filename == "drf.jsonl" and not trace_path.exists():
                trace_path = run_dir / "nrdrf.jsonl"
            records = read_jsonl(trace_path)
            summary = next(row for row in records if row["type"] == "summary")
            users = [row for row in records if row["type"] == "user"]
            states = [row for row in records if row["type"] in ("external", "operation")]
            average_shares = [row["average_share"] for row in users
                              if row["average_share"] is not None]
            summaries.append({
                "run": run_info["run"], "algorithm": label,
                "failed": summary["failed"], "horizon": summary["horizon"],
                "initial_completed": summary["initial_completed"],
                "utilization_percent_1": summary["utilization_percent"][0],
                "utilization_percent_2": summary["utilization_percent"][1],
                "full_attempts": summary["full_attempts"],
                "full_completions": summary["full_completions"],
                "drf_steps": summary["drf_steps"],
                "scheduler_busy_percent": summary["scheduler_busy_percent"],
                "event_delay_mean": summary["event_delay_mean"],
                "event_delay_max": summary["event_delay_max"],
                "operation_timing": json.dumps(summary["operation_timing"], separators=(",", ":")),
                "arrival_resets": summary["arrival_resets"],
                "departure_resets": summary["departure_resets"],
                "users": len(users),
                "mean_average_share": statistics.fmean(average_shares) if average_shares else None,
                "median_average_share": statistics.median(average_shares) if average_shares else None,
                "never_served": sum(row["never_served"] for row in users),
            })
            for user in users:
                user_rows.append({"run": run_info["run"], "algorithm": label, **user})
            plots.append((run_info["run"], label, capacities, states, average_shares))

    write_csv(output / "summary.csv", summaries)
    write_csv(output / "users.csv", user_rows)

    import matplotlib.pyplot as plt

    for run_index in sorted({item[0] for item in plots}):
        fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
        for run, label, capacities, states, _ in plots:
            if run != run_index:
                continue
            times = [0.0]
            used_1 = [0.0]
            used_2 = [0.0]
            for row in states:
                times.append(row["time"])
                used_1.append(100.0 * row["used"][0] / capacities[0])
                used_2.append(100.0 * row["used"][1] / capacities[1])
            axes[0].step(times, used_1, where="post", label=label)
            axes[1].step(times, used_2, where="post", label=label)
        axes[0].set_ylabel("Resource 1 used (%)")
        axes[1].set_ylabel("Resource 2 used (%)")
        axes[1].set_xlabel("Simulation time")
        axes[0].legend()
        axes[1].legend()
        fig.tight_layout()
        fig.savefig(output / f"utilization_run_{run_index:04d}.png", dpi=160)
        plt.close(fig)

    labels = [label for label, _ in RUN_FILES]
    values = [[share for _, label, _, _, shares in plots if label == wanted
               for share in shares] for wanted in labels]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.boxplot(values, showfliers=False)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels, rotation=15)
    ax.set_ylabel("Per-user average dominant share")
    fig.tight_layout()
    fig.savefig(output / "average_share_by_algorithm.png", dpi=160)
    plt.close(fig)
    print(json.dumps({"summary": str(output / "summary.csv"),
                      "users": str(output / "users.csv"),
                      "plots": len(list(output.glob("*.png")))}))


if __name__ == "__main__":
    main()
