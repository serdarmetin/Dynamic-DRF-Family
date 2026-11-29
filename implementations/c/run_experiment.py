#!/usr/bin/env python3
"""Generate one matched workload and run NRDRF, RDRF, and two DPDRF settings."""
import argparse
import hashlib
import importlib.util
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

from run_c import KEYS, run


RUNS = (
    ("nrdrf", "nrdrf.jsonl", F(0)),
    ("rdrf", "rdrf.jsonl", F(0)),
    ("dpdrf", "dpdrf_reserve_0.jsonl", F(0)),
    ("dpdrf", "dpdrf_reserve_7p5.jsonl", F(3, 40)),
)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def calibration_from(path):
    if path is None:
        return {"by_population": {"1": dict.fromkeys(KEYS, 0.0)}}, None
    data = json.loads(path.read_text())
    if "by_population" not in data:
        raise ValueError("calibration JSON must contain by_population")
    return data, 1.0


def write_jsonl(path, rows):
    with path.open("w") as stream:
        for row in rows:
            stream.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")


def main():
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path,
                        default=root / "experiments/failure-time-extension/run_dynamic.py")
    parser.add_argument("--matched-generator", type=Path,
                        default=root / "pilots/matched-pdrf/run_matched.py")
    parser.add_argument("--static-results", type=Path,
                        default=root / "pilots/capacity-buffer/results")
    parser.add_argument("--output", type=Path,
                        default=root / "experiments/native-c/results")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--horizon", type=float, default=100.0)
    parser.add_argument("--arrival-rate", type=float, default=200.0)
    parser.add_argument("--departure-rate", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=20261123)
    parser.add_argument("--k", default="1.999")
    parser.add_argument("--timeout", type=float, default=600.0,
                        help="maximum seconds allowed for each scheduler program")
    parser.add_argument("--calibration", type=Path,
                        help="optional measured cost table; omitted means instantaneous controller costs")
    args = parser.parse_args()

    if args.runs < 1 or args.horizon <= 0 or args.arrival_rate <= 0 or args.departure_rate <= 0:
        parser.error("runs, horizon, arrival rate, and departure rate must be positive")
    args.output.mkdir(parents=True, exist_ok=True)

    engine = load_module(args.engine, "native_c_engine")
    generator = load_module(args.matched_generator, "matched_workload_generator")
    static, ratio, capacities, initial_demands = engine.load_inputs(args.static_results, F(args.k))
    calibration, seconds_per_unit = calibration_from(args.calibration)
    manifest_runs = []

    for run_index in range(args.runs):
        trace = list(generator.event_stream(
            engine, static, initial_demands, run_index, args.seed,
            args.arrival_rate, args.departure_rate, args.horizon))
        trace_json = [[t, kind, user_id, list(demand)]
                      for t, kind, user_id, demand in trace]
        run_dir = args.output / f"run_{run_index:04d}"
        run_dir.mkdir(parents=True, exist_ok=True)
        trace_digest = hashlib.sha256(
            json.dumps(trace_json, separators=(",", ":")).encode()).hexdigest()

        workload = {
            "run": run_index,
            "seed": args.seed,
            "arrival_seed": args.seed + 4 * run_index,
            "demand_seed": args.seed + 4 * run_index + 1,
            "duration_seed": args.seed + 4 * run_index + 2,
            "capacity_scale": args.k,
            "capacities": [str(value) for value in capacities],
            "initial_demands": [list(demand) for demand in initial_demands],
            "trace": trace_json,
            "trace_sha256": trace_digest,
            "horizon": args.horizon,
            "arrival_rate": args.arrival_rate,
            "departure_rate": args.departure_rate,
            "seconds_per_unit": seconds_per_unit,
            "calibration": calibration,
        }
        (run_dir / "workload.json").write_text(
            json.dumps(workload, indent=2, allow_nan=False) + "\n")

        outputs = []
        for policy, filename, reserve in RUNS:
            records = run(
                Path(__file__).resolve().parent, policy,
                capacities, initial_demands, trace, calibration,
                math.inf if seconds_per_unit is None else seconds_per_unit,
                args.horizon, reserve, states=True, timeout=args.timeout)
            output_path = run_dir / filename
            write_jsonl(output_path, records)
            outputs.append({"policy": policy, "reserve": str(reserve),
                            "file": filename})
        manifest_runs.append({
            "run": run_index, "directory": run_dir.name,
            "events": len(trace), "trace_sha256": trace_digest,
            "outputs": outputs,
        })

    manifest = {
        "generator": str(args.matched_generator),
        "capacity_and_initial_demands_source": str(args.static_results),
        "parameters": {
            "runs": args.runs, "horizon": args.horizon,
            "arrival_rate": args.arrival_rate,
            "departure_rate_per_user": args.departure_rate,
            "capacity_scale": args.k, "seed": args.seed,
            "initial_users": len(initial_demands),
            "timing_mode": "instantaneous" if args.calibration is None else "calibrated",
            "calibration_file": str(args.calibration) if args.calibration else None,
        },
        "capacities_exact": [str(value) for value in capacities],
        "runs": manifest_runs,
    }
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"output": str(args.output), "runs": len(manifest_runs),
                      "executions": len(manifest_runs) * len(RUNS)}))


if __name__ == "__main__":
    main()
