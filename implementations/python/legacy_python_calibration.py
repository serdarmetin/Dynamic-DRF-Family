#!/usr/bin/env python3
"""Calibrate Python scheduler costs and adaptively validate interpolation.

The resulting costs model the Python reference operations. They are not
measurements of the standalone C executables.
"""

import argparse
import heapq
import importlib.util
import json
import platform
import statistics
import sys
import time
from fractions import Fraction
from pathlib import Path

from scheduling_reference import drain_step, extended


KEYS = (
    "full_dpdrf_seconds",
    "drf_step_seconds",
    "drf_reset_seconds",
    "dpdrf_dispatch_seconds",
    "drf_dispatch_seconds",
)


def measure_population(engine, ratio, caps, demands, population):
    repeated = (demands * ((population + len(demands) - 1) // len(demands)))
    users_at_size = repeated[:population]
    scaled_caps = tuple(capacity * population / len(demands) for capacity in caps)
    full = []
    step = []
    reset = []
    counts = []

    for repetition in range(31):
        users = {
            i: engine.User(demand, engine.weight(demand, ratio))
            for i, demand in enumerate(users_at_size)
        }
        start = time.process_time_ns()
        extended(engine, users, scaled_caps)
        elapsed = (time.process_time_ns() - start) / 1e9
        if repetition:
            full.append(elapsed)

        start = time.process_time_ns()
        heap = [(0, i) for i in users]
        heapq.heapify(heap)
        elapsed = (time.process_time_ns() - start) / 1e9
        if repetition:
            reset.append(elapsed)

        used = [0, 0]
        steps = 0
        start = time.process_time_ns()
        while heap:
            drain_step(heap, users, used, scaled_caps)
            steps += 1
        elapsed = (time.process_time_ns() - start) / 1e9
        if repetition:
            step.append(elapsed / steps)
            counts.append(steps)

    target, _, _, cutoff = extended(
        engine,
        {
            i: engine.User(demand, engine.weight(demand, ratio))
            for i, demand in enumerate(users_at_size)
        },
        scaled_caps,
    )
    dispatch = {}

    for kind in ("dpdrf", "drf"):
        samples = []
        for repetition in range(31):
            start = time.process_time_ns()
            for j in range(3000):
                demand = users_at_size[j % population]
                weight = engine.weight(demand, ratio)
                if kind == "dpdrf":
                    tasks = target.numerator // (target.denominator * weight)
                    if cutoff is not None and tasks * weight <= cutoff:
                        tasks += 1
                    all(tasks * demand[r] <= int(scaled_caps[r]) for r in range(2))
                else:
                    heap = [(j, 0)]
                    heapq.heappush(heap, (weight, 1))
                    heapq.heappop(heap)
            elapsed = (time.process_time_ns() - start) / 3e12
            if repetition:
                samples.append(elapsed)
        dispatch[kind] = statistics.median(samples)

    return {
        "full_dpdrf_seconds": statistics.median(full),
        "drf_step_seconds": statistics.median(step),
        "drf_reset_seconds": statistics.median(reset),
        "dpdrf_dispatch_seconds": dispatch["dpdrf"],
        "drf_dispatch_seconds": dispatch["drf"],
        "drf_full_steps": statistics.median(counts),
        "full_dpdrf_range": [min(full), max(full)],
    }


def interpolate(lower, upper, fraction):
    return {
        key: lower[key] + fraction * (upper[key] - lower[key])
        for key in KEYS
    }


def calibrate(engine, ratio, caps, demands, lower=100, upper=400,
              tolerance=0.05):
    knots = {
        str(lower): measure_population(engine, ratio, caps, demands, lower),
        str(upper): measure_population(engine, ratio, caps, demands, upper),
    }
    validation = {}

    def check_interval(left, right):
        if right - left < 2:
            return

        midpoint = (left + right) // 2
        fraction = (midpoint - left) / (right - left)
        predicted = interpolate(knots[str(left)], knots[str(right)], fraction)
        measured = measure_population(
            engine, ratio, caps, demands, midpoint
        )
        errors = {
            key: abs(predicted[key] - measured[key]) / measured[key]
            for key in KEYS
        }
        validation[str(midpoint)] = {
            "predicted": predicted,
            "measured": {key: measured[key] for key in KEYS},
            "relative_error": errors,
        }

        if max(errors.values()) > tolerance:
            knots[str(midpoint)] = measured
            check_interval(left, midpoint)
            check_interval(midpoint, right)

    check_interval(lower, upper)

    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "implementation": "Python reference scheduler",
        "measurement_clock": "process CPU time via time.process_time_ns",
        "repetitions": 30,
        "warmup_repetitions": 1,
        "interpolation_tolerance": tolerance,
        "by_population": {
            key: knots[key] for key in sorted(knots, key=int)
        },
        "validation_by_population": {
            key: validation[key] for key in sorted(validation, key=int)
        },
        "scope": (
            "Python process CPU time; observer and logging excluded. "
            "DRF step cost includes failed-fit checks. Dispatch is a "
            "microbenchmark approximation, not an instruction-level model."
        ),
    }


def main():
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--engine",
        type=Path,
        default=root / "experiments/failure-time-extension/run_dynamic.py",
    )
    parser.add_argument(
        "--static-results",
        type=Path,
        default=root / "pilots/capacity-buffer/results",
    )
    parser.add_argument("--capacity-scale", default="1.5")
    parser.add_argument("--lower", type=int, default=100)
    parser.add_argument("--upper", type=int, default=400)
    parser.add_argument("--tolerance", type=float, default=0.05)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    spec = importlib.util.spec_from_file_location("timing_engine", args.engine)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)

    _, ratio, capacities, demands = engine.load_inputs(
        args.static_results, Fraction(args.capacity_scale)
    )
    result = calibrate(
        engine,
        ratio,
        capacities,
        demands,
        args.lower,
        args.upper,
        args.tolerance,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "output": str(args.output),
                "knots": len(result["by_population"]),
                "validation_populations": len(
                    result["validation_by_population"]
                ),
                "tolerance": result["interpolation_tolerance"],
            }
        )
    )


if __name__ == "__main__":
    main()
