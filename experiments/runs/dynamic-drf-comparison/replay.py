#!/usr/bin/env python3
"""Replay the saved one-second main workloads, preserving new outputs separately."""
import argparse
import gzip
import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path
import platform
import statistics
import subprocess
import sys

repo = Path(__file__).resolve().parents[3]
build = repo / "implementations/emulated timing/c"
sys.path.insert(0, str(build))
from run_c import run

archive = repo / "obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/experiments/runs/revised-execution-results/run/main"
policies = (
    ("target", "target_drf", Fraction(0)),
    ("reverse", "reverse_drf", Fraction(0)),
    ("dpdrf_0", "dpdrf", Fraction(0)),
    ("dpdrf_02", "dpdrf", Fraction(1, 50)),
    ("dpdrf_04", "dpdrf", Fraction(1, 25)),
    ("dpdrf_075", "dpdrf", Fraction(3, 40)),
)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", required=True, type=Path, help="new directory for replay results")
parser.add_argument("--workloads", type=Path, default=archive,
                    help="directory containing the saved workload case folders")
args = parser.parse_args()
cases = sorted(args.workloads.glob("*-t1-*/workload.json"))
if len(cases) != 18:
    parser.error(f"expected 18 one-second workloads in {args.workloads}, found {len(cases)}")
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=False)

cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
save(output / "manifest.json", {
    "base_commit": subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip(),
    "system": platform.platform(),
    "cpu": cpu,
    "cpu_model": next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),
    "source_sha256": {p.name: sha(p) for p in sorted(build.iterdir()) if p.suffix in (".c", ".h", ".py") or p.name == "Makefile"},
    "workload_sha256": {p.parent.name: sha(p) for p in cases},
})
results = []
for index, path in enumerate(cases):
    workload = json.loads(path.read_text())
    case = path.parent.name
    dest = output / "runs" / case
    dest.mkdir(parents=True, exist_ok=True)
    # Rotate measurement order across cases.
    start = index % len(policies)
    for label, executable, reserve in policies[start:] + policies[:start]:
        rows = run(build, executable, workload["capacities"], workload["initial_demands"],
                   workload["trace"], None, workload["seconds_per_unit"], workload["horizon"], reserve)
        summaries = [row for row in rows if row["type"] == "summary"]
        summary, = summaries
        assert not summary["failed"] and summary["horizon"] == workload["horizon"], (case, label, summary)
        users = sorted((r for r in rows if r["type"] == "user" and not r["initial"] and r["completed"]),
                       key=lambda r: r["observed_duration"])
        waits = [r["waiting_to_first"] for r in users if r["waiting_to_first"] is not None]
        shares = [r["average_share"] for r in users]
        quarter = len(shares) // 4
        result = {
            "case": case, "policy": label, "completed_newcomers": len(users),
            "unserved": len(users) - len(waits), "mean_first_wait_us": 1e6 * statistics.mean(waits) if waits else None,
            "newcomer_share_p05_pct": 100 * statistics.quantiles(shares, n=100, method="inclusive")[4],
            "long_short_share_ratio": statistics.mean(shares[-quarter:]) / statistics.mean(shares[:quarter]),
            "utilization_percent": summary["utilization_percent"],
            "scheduler_stops": summary["scheduler_stops"],
            "scheduler_ms": 1000 * sum(x["seconds"] for x in summary["operation_timing"].values()),
        }
        with gzip.open(dest / f"{label}.jsonl.gz", "wt") as stream:
            for row in rows:
                stream.write(json.dumps(row, allow_nan=False) + "\n")
        results.append(result)
    save(output / "results.json", results)
    print(case, flush=True)
