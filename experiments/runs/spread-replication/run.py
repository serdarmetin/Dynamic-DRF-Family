#!/usr/bin/env python3
"""Generate and replay 20 fresh, paired workload blocks."""
import argparse
import csv
import hashlib
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import statistics as stats
import subprocess
import sys
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "implementations/emulated timing/c"
sys.path.insert(0, str(BUILD))
from run_c import run

SPREADS = ("0.05", "0.15", "0.25")
CAPACITIES = (1, 2, 4)
BLOCKS = range(20)
DEMAND_SEED = 2026120600
EVENT_SEED = 20261206
POLICIES = (
    ("target", "target_drf", Fraction(0)),
    ("reverse", "reverse_drf", Fraction(0)),
    ("dpdrf_0", "dpdrf", Fraction(0)),
    ("dpdrf_02", "dpdrf", Fraction(1, 50)),
)

RESERVE_POLICIES = (
    ("dpdrf_04", "dpdrf", Fraction(1, 25)),
    ("dpdrf_075", "dpdrf", Fraction(3, 40)),
)


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def workload(block, spread, engine, static, matched):
    parameters = dict(reference_grid=10000, mu=0.5, sigma=float(spread))
    seed = DEMAND_SEED + block
    demands = static.generate(200, seed, 10000, 0.5, float(spread))
    base, *_ = static.balance(demands, seed + 1000)
    trace = list(matched.event_stream(engine, {"parameters": parameters}, demands,
                                      block, EVENT_SEED, 200, 1, 10))
    return demands, base, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reserve-supplement", action="store_true",
                        help="Run only the additional 4%% and 7.5%% reserves at base capacity.")
    args = parser.parse_args()
    scales = (1,) if args.reserve_supplement else CAPACITIES
    policies = RESERVE_POLICIES if args.reserve_supplement else POLICIES
    cases = tuple(product(BLOCKS, SPREADS, scales))
    args.output.mkdir(parents=True, exist_ok=False)
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    engine = load("experiments/pilots/failure-time-extension/run_dynamic.py", "spread_engine")
    static = load("experiments/pilots/capacity-buffer/run_pilot.py", "spread_static")
    matched = load("experiments/pilots/matched-pdrf/run_matched.py", "spread_matched")
    cpu_model = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                     if line.startswith("model name"))
    manifest = dict(cpu=cpu, cpu_model=cpu_model, blocks=list(BLOCKS), spreads=SPREADS,
                    capacities=scales, policies=[label for label, *_ in policies], demand_seed=DEMAND_SEED, event_seed=EVENT_SEED,
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    python=sys.version.split()[0],
                    compiler=subprocess.check_output(["cc", "--version"], text=True).splitlines()[0],
                    workload_hashes={})
    workloads = {k: workload(*k, engine, static, matched) for k in product(BLOCKS, SPREADS)}
    # Event times and user IDs are identical across spreads within each block.
    for block in BLOCKS:
        event_keys = [[event[:3] for event in workloads[block, spread][2]] for spread in SPREADS]
        assert event_keys[0] == event_keys[1] == event_keys[2]
    fields = ("block", "spread", "capacity", "policy", "cpu_pct", "memory_pct", "scheduler_ms",
              "stops", "wait_us", "share_p05_pct", "completed", "unserved")
    with (args.output / "results.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields)
        for index, (block, spread, scale) in enumerate(cases):
            demands, base, trace = workloads[block, spread]
            capacities = tuple(round(value * 3 * scale / 2) for value in base)
            key = f"{block}-{spread}-{scale}"
            manifest["workload_hashes"][key] = hashlib.sha256(
                json.dumps((capacities, demands, trace), separators=(",", ":")).encode()
            ).hexdigest()
            order = index % len(policies)
            for label, binary, reserve in policies[order:] + policies[:order]:
                rows = run(BUILD, binary, capacities, demands, trace, None, 1, 10, reserve)
                summary, = (r for r in rows if r["type"] == "summary")
                assert not summary["failed"] and summary["horizon"] == 10, (key, label)
                users = [r for r in rows if r["type"] == "user" and not r["initial"] and r["completed"]]
                waits = [r["waiting_to_first"] for r in users if r["waiting_to_first"] is not None]
                shares = [r["average_share"] for r in users]
                writer.writerow((block, spread, scale, label, *summary["utilization_percent"],
                                 1000 * sum(x["seconds"] for x in summary["operation_timing"].values()),
                                 summary["scheduler_stops"], 1e6 * stats.mean(waits) if waits else None,
                                 100 * stats.quantiles(shares, n=100, method="inclusive")[4],
                                 len(users), len(users) - len(waits)))
            handle.flush()
            if (index + 1) % 9 == 0:
                print(f"{index + 1}/{len(cases)} workloads completed", flush=True)
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
