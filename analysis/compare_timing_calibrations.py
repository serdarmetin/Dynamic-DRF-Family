#!/usr/bin/env python3
"""Compare repeated timing calibrations over their shared population range."""

import json
import math
import statistics
import sys
from pathlib import Path


KEYS = (
    "full_dpdrf_seconds",
    "drf_step_seconds",
    "drf_reset_seconds",
    "dpdrf_dispatch_seconds",
    "drf_dispatch_seconds",
)


def complexity(key, population):
    if key == "full_dpdrf_seconds":
        return population * math.log2(population + 1)
    if key == "drf_reset_seconds":
        return population
    if key == "dpdrf_dispatch_seconds":
        return 0
    return math.log2(population + 1)


def estimate(result, key, population):
    knots = result["by_population"]
    sizes = sorted(map(int, knots))
    if key == "dpdrf_dispatch_seconds":
        return statistics.fmean(knots[str(n)][key] for n in sizes)

    right = next(i for i, n in enumerate(sizes) if n >= population)
    right = max(1, right)
    left_n, right_n = sizes[right - 1], sizes[right]
    left, upper = knots[str(left_n)][key], knots[str(right_n)][key]
    x = complexity(key, population)
    x0 = complexity(key, left_n)
    x1 = complexity(key, right_n)
    return left + (x - x0) * (upper - left) / (x1 - x0)


def percentile(values, p):
    values = sorted(values)
    index = (len(values) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(values) - 1)
    return values[lower] + (index - lower) * (values[upper] - values[lower])


def main():
    paths = [Path(name) for name in sys.argv[1:]]
    if len(paths) < 2:
        raise SystemExit("Pass at least two calibration JSON files.")

    results = [json.loads(path.read_text()) for path in paths]
    lower = max(int(min(map(int, result["by_population"]))) for result in results)
    upper = min(int(max(map(int, result["by_population"]))) for result in results)
    grid = range(lower, upper + 1)
    summary = {
        "runs": [str(path) for path in paths],
        "shared_population_range": [lower, upper],
        "per_metric_relative_run_spread": {},
        "adaptive_calibration": [],
    }

    for key in KEYS:
        cvs = []
        for population in grid:
            values = [estimate(result, key, population) for result in results]
            mean = statistics.fmean(values)
            cvs.append(statistics.pstdev(values) / mean if mean else 0)
        summary["per_metric_relative_run_spread"][key] = {
            "median_cv": statistics.median(cvs),
            "p95_cv": percentile(cvs, 0.95),
            "maximum_cv": max(cvs),
            "population_at_maximum_cv": lower + cvs.index(max(cvs)),
        }

    for path, result in zip(paths, results):
        summary["adaptive_calibration"].append({
            "run": str(path),
            "knot_count": len(result["by_population"]),
            "midpoint_count": len(result["validation_by_population"]),
            "python": result["python"],
            "platform": result["platform"],
        })

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
