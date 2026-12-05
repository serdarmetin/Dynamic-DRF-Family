"""Run the manuscript's matched emulated timing experiments on Linux."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import os
import platform
import random
import subprocess
import sys
import time
from pathlib import Path
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "implementations/emulated timing/c"
sys.path.insert(0, str(BUILD))
from run_experiment import RUNS, load_module, run

SEED = 20261127
HORIZONS = {"main": 10, "duration": 50}


def write_json(path, data):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def duration_workloads(engine, demands, parameters, rep):
    seed = SEED + 4 * rep
    arrivals = random.Random(seed)
    draw = engine.sampler(parameters, random.Random(seed + 1))
    durations = random.Random(seed + 2)
    types = random.Random(20261127000 + rep)
    population = [(0.0, d) for d in demands]
    arrival = arrivals.expovariate(200)
    while arrival < HORIZONS["duration"]:
        population.append((arrival, draw()))
        arrival += arrivals.expovariate(200)

    labels = []
    traces = {"exponential": [], "mixture": []}
    for user_id, (arrival, demand) in enumerate(population):
        long = types.random() < 0.2
        base = durations.expovariate(1)
        labels.append("long" if long else "short")
        for law, trace in traces.items():
            duration = base
            if law == "mixture":
                duration *= 25 / 7 if long else 5 / 14
            if user_id >= len(demands):
                trace.append((arrival, "arrival", user_id, demand))
            if arrival + duration < HORIZONS["duration"]:
                trace.append((arrival + duration, "departure", user_id, demand))
    for trace in traces.values():
        trace.sort(key=lambda e: (e[0], e[1] != "departure", e[2]))
    return traces, labels


def verify(rows, policy):
    summary, = (row for row in rows if row["type"] == "summary")
    users = 0
    for row in rows:
        if row["type"] != "user":
            continue
        parts = [row[k] for k in ("wait_scheduler_busy", "wait_scheduling", "wait_resources")]
        endpoint = row["waiting_to_first"]
        if endpoint is None:
            endpoint = row["end"] - row["arrival"]
        if (any(v < 0 for v in parts)
                or not math.isclose(sum(parts), endpoint, abs_tol=1e-10)
                or not math.isclose(row["wait_observed"], endpoint, abs_tol=1e-10)
                or (policy != "nrdrf" and parts[2] != 0)):
            raise ValueError(f"{policy}: invalid wait breakdown for user {row['user_id']}")
        users += 1
    return summary, users


def cases(study, engine, static, matched, time_scales=(1, 60)):
    if study == "pilot":
        parameters = {"reference_grid": 10000, "mu": .5, "sigma": .15}
        demands = static.generate(200, 20261122, 10000, .5, .15)
        base, _, _, balance = static.balance(demands, 20261123)
        trace = list(matched.event_stream(engine, {"parameters": parameters}, demands,
                                          0, 20261123, 200, 1, 10))
        capacities = tuple(math.floor(v * Fraction("1.999")) for v in base)
        for rep in range(3):
            yield f"repeat-{rep + 1:02d}", capacities, demands, trace, dict(
                rep=rep, demand_seed=20261122, event_seed=20261123,
                parameters=parameters, capacity_scale="1.999", seconds_per_unit=1,
                horizon=10, duration_law="exponential", balance=balance)
        return
    spreads = ("0.05", "0.15", "0.25") if study == "main" else ("0.15",)
    multipliers = (1, 2, 4) if study == "main" else (1, 4)
    for rep, spread in itertools.product(range(2), spreads):
        seed = 2026112700 + rep
        parameters = {"reference_grid": 10000, "mu": .5, "sigma": float(spread)}
        demands = static.generate(200, seed, 10000, .5, float(spread))
        base, _, _, balance = static.balance(demands, seed + 1000)
        if study == "main":
            trace = list(matched.event_stream(engine, {"parameters": parameters}, demands,
                                              rep, SEED, 200, 1, HORIZONS[study]))
            traces, labels = {"exponential": trace}, None
        else:
            traces, labels = duration_workloads(engine, demands, parameters, rep)
        for m, scale, (law, trace) in itertools.product(multipliers, time_scales, traces.items()):
            tag = f"r{rep}-s{spread}-c{m}-t{scale}-{law}"
            meta = dict(rep=rep, demand_seed=seed, event_seed=SEED + 4 * rep,
                        parameters=parameters, multiplier=m, seconds_per_unit=scale,
                        horizon=HORIZONS[study], duration_law=law, type_by_user_id=labels,
                        balance=balance)
            yield tag, tuple(round(value * 3 * m / 2) for value in base), demands, trace, meta


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--study", choices=("pilot", "main", "duration", "all"), default="all")
    cli.add_argument("--seconds-per-unit", type=int, choices=(1, 60),
                     help="Select one time mapping for the main and duration studies.")
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--generate-only", action="store_true", help="Save workloads without running schedulers.")
    args = cli.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if not args.generate_only:
        cpu = min(os.sched_getaffinity(0))
        os.sched_setaffinity(0, {cpu})
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        sources = [path for path in BUILD.iterdir() if path.suffix in {".c", ".h", ".py"}
                   or path.name == "Makefile"]
        sources += [Path(__file__).resolve(),
                    ROOT / "experiments/pilots/failure-time-extension/run_dynamic.py",
                    ROOT / "experiments/pilots/capacity-buffer/run_pilot.py",
                    ROOT / "experiments/pilots/matched-pdrf/run_matched.py"]
        manifest = dict(commit=commit, cpu=cpu, host=platform.platform(), python=platform.python_version(),
                        compiler=subprocess.check_output(["cc", "--version"], text=True).splitlines()[0],
                        source_hashes={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                       for p in sorted(sources)})
        manifest_path = output / "manifest.json"
        if manifest_path.exists():
            if json.loads(manifest_path.read_text()) != manifest:
                cli.error("Source or runtime metadata changed. Use a new --output directory.")
        elif any(p.name not in HORIZONS and p.name != "pilot"
                                             for p in output.iterdir()):
            cli.error("Use a new directory or resume from an existing experiment manifest.")
        else:
            write_json(manifest_path, manifest)

        subprocess.run(["make", "-B"], cwd=BUILD, check=True)
    engine = load_module(ROOT / "experiments/pilots/failure-time-extension/run_dynamic.py", "full_engine")
    static = load_module(ROOT / "experiments/pilots/capacity-buffer/run_pilot.py", "full_static")
    matched = load_module(ROOT / "experiments/pilots/matched-pdrf/run_matched.py", "full_matched")
    studies = HORIZONS if args.study == "all" else (args.study,)
    time_scales = (args.seconds_per_unit,) if args.seconds_per_unit else (1, 60)
    for study in studies:
        for tag, capacities, demands, trace, meta in cases(study, engine, static, matched, time_scales):
            case = output / study / tag
            case.mkdir(parents=True, exist_ok=True)
            workload = dict(meta, capacities=capacities, initial_demands=demands, trace=trace)
            workload_path = case / "workload.json"
            if workload_path.exists():
                saved = json.loads(workload_path.read_text())
                if saved != json.loads(json.dumps(workload, allow_nan=False)):
                    cli.error(f"Workload differs in {case}. Use a new --output directory.")
            else:
                write_json(workload_path, workload)
            if args.generate_only:
                print(study, tag, f"{len(trace)} events", flush=True)
                continue
            for policy, name, reserve in RUNS:
                summary_path = case / (Path(name).stem + ".summary.json")
                raw = case / (name + ".gz")
                if summary_path.is_file() and raw.is_file():
                    continue
                start = time.monotonic()
                rows = run(BUILD, policy, capacities, demands, trace, None,
                           meta["seconds_per_unit"], meta["horizon"], reserve)
                elapsed = time.monotonic() - start
                summary, users = verify(rows, policy)
                temp = raw.with_suffix(".tmp")
                with gzip.open(temp, "wt") as stream:
                    for row in rows:
                        stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
                temp.replace(raw)
                write_json(summary_path, dict(policy=policy, reserve=str(reserve), wall_seconds=elapsed,
                                              users_checked=users, summary=summary))
                print(study, tag, Path(name).stem, f"{elapsed:.2f} s", flush=True)


if __name__ == "__main__":
    main()
