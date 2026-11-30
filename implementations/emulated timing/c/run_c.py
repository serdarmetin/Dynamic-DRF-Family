#!/usr/bin/env python3
"""Export a supplied workload to one live-timing C scheduler."""
import argparse
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

KEYS = ()


def rational_text(value):
    value = Fraction(value)
    return f"{value.numerator}/{value.denominator}"


def encode(caps, demands, trace, calibration=None, scale=1.0,
           horizon=100.0, reserve=Fraction(3, 40)):
    del calibration
    capacity_line = (
        f"{math.floor(Fraction(caps[0]))} "
        f"{math.floor(Fraction(caps[1]))}"
    )
    lines = [
        capacity_line,
        rational_text(reserve),
        f"{horizon:.17g} {scale:.17g}",
        f"{len(demands)} {len(trace)}",
    ]
    lines.extend(f"{d[0]} {d[1]}" for d in demands)
    for time, kind, user_id, demand in trace:
        event_code = "A" if kind == "arrival" else "D"
        lines.append(
            f"{time:.17g} {event_code} {user_id} "
            f"{demand[0]} {demand[1]}"
        )
    return "\n".join(lines) + "\n"


def run(binary, policy, *args, states=False, **kwargs):
    executable = Path(binary)
    if executable.is_dir():
        executable = executable / policy
    command = [str(executable.resolve())]
    if states:
        command.append("--states")
    process = subprocess.run(
        command,
        input=encode(*args, **kwargs),
        text=True,
        capture_output=True,
        check=True,
    )
    return [
        json.loads(line)
        for line in process.stdout.splitlines()
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "workload",
        type=Path,
        help="JSON workload, schema in README",
    )
    parser.add_argument(
        "--binary",
        type=Path,
        help="executable path; defaults to the executable matching policy",
    )
    args = parser.parse_args()
    data = json.loads(args.workload.read_text())
    binary = args.binary or Path(__file__).resolve().parent
    records = run(
        binary,
        data["policy"],
        data["capacities"],
        data["initial_demands"],
        data["trace"],
        None,
        data["seconds_per_unit"],
        data["horizon"],
        Fraction(data.get("reserve", "3/40")),
    )
    for row in records:
        print(json.dumps(row))


if __name__ == "__main__":
    main()
