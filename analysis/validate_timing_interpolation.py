#!/usr/bin/env python3
"""Check complexity-aware endpoint predictions at the saved midpoint."""

import json
import math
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
        def coordinate(key, population):
            logn = math.log2(population + 1)
            if key == "full_dpdrf_seconds":
                return population * logn
            if key in ("drf_step_seconds", "drf_dispatch_seconds"):
                return logn
            if key == "drf_reset_seconds":
                return population
            return 0

        for key in KEYS:
            if key == "dpdrf_dispatch_seconds":
                predicted = (low[key] + high[key]) / 2
            else:
                fraction = (
                    coordinate(key, HOLDOUT) - coordinate(key, LOWER)
                ) / (coordinate(key, UPPER) - coordinate(key, LOWER))
                predicted = low[key] + fraction * (high[key] - low[key])
            measured = middle[key]
            errors[key].append(abs(predicted - measured) / measured * 100)

    result = {
        "profiles": len(profiles),
        "holdout_population": HOLDOUT,
        "models": {
            "full_dpdrf_seconds": "n log2(n + 1)",
            "drf_step_seconds": "log2(n + 1)",
            "drf_reset_seconds": "n",
        },
        "excluded": {
            "dpdrf_dispatch_seconds": (
                "Archived benchmark recalculated the user's weight inside the "
                "timed loop instead of reusing the precomputed runtime value."
            ),
            "drf_dispatch_seconds": (
                "Archived benchmark used a two-entry heap and did not measure "
                "population-dependent insertion cost."
            ),
        },
    }
    for key, values in errors.items():
        result[key] = {
            "mean_absolute_relative_error_percent": statistics.mean(values),
            "median_absolute_relative_error_percent": statistics.median(values),
            "maximum_absolute_relative_error_percent": max(values),
        }

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
