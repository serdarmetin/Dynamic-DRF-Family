#!/usr/bin/env python3
"""Check linear interpolation at the saved interior population of each profile."""

import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CALIBRATIONS = (
    ROOT
    / "obsoloted-trajectories"
    / "incremental-drf"
    / "sweep-batch-01"
)
KEYS = (
    "full_dpdrf_seconds",
    "drf_step_seconds",
    "drf_reset_seconds",
    "dpdrf_dispatch_seconds",
    "drf_dispatch_seconds",
)
LOWER, HOLDOUT, UPPER = 100, 200, 400


def main():
    errors = {key: [] for key in KEYS}
    profiles = sorted(CALIBRATIONS.glob("*/calibration.json"))

    for path in profiles:
        data = json.loads(path.read_text())["by_population"]
        low = data[str(LOWER)]
        middle = data[str(HOLDOUT)]
        high = data[str(UPPER)]
        fraction = (HOLDOUT - LOWER) / (UPPER - LOWER)

        for key in KEYS:
            predicted = low[key] + fraction * (high[key] - low[key])
            measured = middle[key]
            errors[key].append(abs(predicted - measured) / measured * 100)

    result = {"profiles": len(profiles), "holdout_population": HOLDOUT}
    for key, values in errors.items():
        result[key] = {
            "mean_absolute_relative_error_percent": statistics.mean(values),
            "median_absolute_relative_error_percent": statistics.median(values),
            "maximum_absolute_relative_error_percent": max(values),
        }

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
