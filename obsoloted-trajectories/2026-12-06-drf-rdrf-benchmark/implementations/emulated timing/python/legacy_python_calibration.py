#!/usr/bin/env python3
"""Calibrate Python scheduler costs and adaptively validate interpolation.

The resulting costs model the Python reference operations. They are not
measurements of the standalone C executables.
"""

import argparse
import heapq
import importlib.util
import json
import math
import platform
import random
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


def measure_population(engine, ratio, caps, demands, population, seed):
    users_at_size = (
        demands
        if population == len(demands)
        else random.Random(seed + population).sample(demands, population)
    )
    scaled_caps = caps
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

    dispatch_pool = {
        i: engine.User(demand, engine.weight(demand, ratio))
        for i, demand in enumerate(users_at_size)
    }
    target, _, dpdrf_counts, cutoff = extended(
        engine, dispatch_pool, scaled_caps
    )
    used = [
        sum(dpdrf_counts[i] * user.d[r]
            for i, user in dispatch_pool.items())
        for r in range(2)
    ]
    limits = tuple(int(capacity) for capacity in scaled_caps)
    departure_states = [
        [
            used[r] - dpdrf_counts[i] * user.d[r]
            for r in range(2)
        ]
        for i, user in dispatch_pool.items()
    ]
    dispatch = {}

    for kind in ("dpdrf", "drf"):
        samples = []
        for repetition in range(31):
            if kind == "drf":
                initial_heap = [(i / population, i) for i in range(population)]
                heapq.heapify(initial_heap)
                heaps = [initial_heap.copy() for _ in range(3000)]

            start = time.process_time_ns()
            for j in range(3000):
                if kind == "dpdrf":
                    demand = users_at_size[j % population]
                    weight = engine.weight(demand, ratio)
                    tasks = target.numerator // (target.denominator * weight)
                    if tasks < 1 or any(
                        used[r] + tasks * demand[r] > limits[r]
                        for r in range(2)
                    ):
                        pass
                    elif cutoff is not None and tasks * weight <= cutoff and all(
                        used[r] + (tasks + 1) * demand[r] <= limits[r]
                        for r in range(2)
                    ):
                        tasks += 1

                    departure_used = departure_states[j % population]
                    if population > 1 and any(used) and all(
                        10 * departure_used[r] < 9 * used[r]
                        for r in range(2)
                        if used[r] > 0
                    ):
                        pass
                else:
                    heapq.heappush(heaps[j], (0, population + j))
            divisor = 6e12 if kind == "dpdrf" else 3e12
            elapsed = (time.process_time_ns() - start) / divisor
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


def complexity(key, population):
    log_population = math.log2(population + 1)

    if key == "full_dpdrf_seconds":
        return population * log_population
    if key in ("drf_step_seconds", "drf_dispatch_seconds"):
        return log_population
    if key == "drf_reset_seconds":
        return population
    return 0


def interpolate(lower, upper, left, right, population):
    prediction = {}

    for key in KEYS:
        if key == "dpdrf_dispatch_seconds":
            prediction[key] = (lower[key] + upper[key]) / 2
            continue

        x = complexity(key, population)
        x0 = complexity(key, left)
        x1 = complexity(key, right)
        fraction = (x - x0) / (x1 - x0)
        prediction[key] = lower[key] + fraction * (upper[key] - lower[key])

    return prediction


def calibrate(engine, ratio, caps, demands, seed, lower=100, upper=400,
              tolerance=0.05):
    knots = {
        str(lower): measure_population(engine, ratio, caps, demands, lower, seed),
        str(upper): measure_population(engine, ratio, caps, demands, upper, seed),
    }
    validation = {}

    def check_interval(left, right):
        if right - left < 2:
            return

        midpoint = (left + right) // 2
        predicted = interpolate(
            knots[str(left)],
            knots[str(right)],
            left,
            right,
            midpoint,
        )
        measured = measure_population(
            engine, ratio, caps, demands, midpoint, seed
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

        scalable_keys = [key for key in KEYS if key != "dpdrf_dispatch_seconds"]
        if max(errors[key] for key in scalable_keys) > tolerance:
            knots[str(midpoint)] = measured
            check_interval(left, midpoint)
            check_interval(midpoint, right)

    check_interval(lower, upper)

    dispatch_samples = {
        population: row["dpdrf_dispatch_seconds"]
        for population, row in knots.items()
    }
    dispatch_samples.update({
        population: row["measured"]["dpdrf_dispatch_seconds"]
        for population, row in validation.items()
    })
    constant_dispatch = statistics.fmean(dispatch_samples.values())

    for row in knots.values():
        row["dpdrf_dispatch_seconds"] = constant_dispatch

    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "implementation": "Python reference scheduler",
        "measurement_clock": "process CPU time via time.process_time_ns",
        "repetitions": 30,
        "warmup_repetitions": 1,
        "interpolation_tolerance": tolerance,
        "interpolation_models": {
            "full_dpdrf_seconds": "n log2(n + 1)",
            "drf_step_seconds": "log2(n + 1)",
            "drf_reset_seconds": "n",
            "dpdrf_dispatch_seconds": "constant; mean of measured knots",
            "drf_dispatch_seconds": "log2(n + 1)",
        },
        "by_population": {
            key: knots[key] for key in sorted(knots, key=int)
        },
        "validation_by_population": {
            key: validation[key] for key in sorted(validation, key=int)
        },
        "scope": (
            "Python process CPU time; observer and logging excluded. "
            "DRF step cost includes failed-fit checks. DPDRF dispatch "
            "is an equal-weight arrival/departure decision benchmark."
        ),
    }


def main():
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--engine",
        type=Path,
        default=root / "experiments/pilots/failure-time-extension/run_dynamic.py",
    )
    parser.add_argument(
        "--static-results",
        type=Path,
        default=root / "experiments/pilots/capacity-buffer/results",
    )
    parser.add_argument("--capacity-scale", default="1.5")
    parser.add_argument("--max-population", type=int, default=400)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--lower", type=int, default=100)
    parser.add_argument("--upper", type=int, default=400)
    parser.add_argument("--tolerance", type=float, default=0.05)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    spec = importlib.util.spec_from_file_location("timing_engine", args.engine)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)

    static = json.loads((args.static_results / "summary.json").read_text())
    parameters = static["parameters"]
    seed = args.seed if args.seed is not None else parameters["seed"]

    if args.upper > args.max_population:
        parser.error("--upper cannot exceed --max-population")

    pilot_spec = importlib.util.spec_from_file_location(
        "capacity_pilot",
        root / "experiments/pilots/capacity-buffer/run_pilot.py",
    )
    pilot = importlib.util.module_from_spec(pilot_spec)
    sys.modules[pilot_spec.name] = pilot
    pilot_spec.loader.exec_module(pilot)

    demands = pilot.generate(
        args.max_population,
        seed,
        parameters["reference_grid"],
        parameters["mu"],
        parameters["sigma"],
    )
    base, _, _, capacity_calibration = pilot.balance(demands, seed + 1)
    ratio = Fraction(capacity_calibration["balanced_ratio_exact"])
    capacities = tuple(
        capacity * Fraction(args.capacity_scale) for capacity in base
    )
    result = calibrate(
        engine,
        ratio,
        capacities,
        demands,
        seed,
        args.lower,
        args.upper,
        args.tolerance,
    )

    try:
        input_path = args.static_results.resolve().relative_to(root).as_posix()
    except ValueError:
        input_path = str(args.static_results)

    result["input_configuration"] = {
        "static_results": input_path,
        "capacity_scale": args.capacity_scale,
        "capacity_basis_population": len(demands),
        "capacity_fixed_across_population": True,
        "initial_population": len(demands),
        "population_sampling": "seeded random subsets without replacement",
        "workload_seed": seed,
        "sigma": parameters.get("sigma"),
        "population_range": [args.lower, args.upper],
    }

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
