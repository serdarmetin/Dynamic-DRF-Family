#!/usr/bin/env python3
"""Export a supplied workload to the C engine; no generation or calibration."""
import argparse
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

KEYS = ('full_dpdrf_seconds', 'drf_step_seconds', 'drf_reset_seconds',
        'dpdrf_dispatch_seconds', 'drf_dispatch_seconds')


def rational_text(value):
    value = Fraction(value)
    return f'{value.numerator}/{value.denominator}'


def encode(caps, demands, trace, calibration, scale, horizon,
           reserve=Fraction(3, 40)):
    capacity_line = f'{math.floor(Fraction(caps[0]))} {math.floor(Fraction(caps[1]))}'
    lines = [capacity_line, rational_text(reserve),
             format(horizon, '.17g') + ' ' + str(len(calibration['by_population']))]
    for n, costs in sorted(calibration['by_population'].items(), key=lambda x: int(x[0])):
        lines.append(str(n) + ' ' + ' '.join(format(costs[k] / scale, '.17g') for k in KEYS))
    lines.append(f'{len(demands)} {len(trace)}')
    lines.extend(f'{d[0]} {d[1]}' for d in demands)
    for t, kind, i, d in trace:
        event_code = "A" if kind == "arrival" else "D"
        lines.append(f'{t:.17g} {event_code} {i} {d[0]} {d[1]}')
    return '\n'.join(lines) + '\n'


def run(binary, policy, *args, states=False, **kwargs):
    executable = Path(binary)
    if executable.is_dir():
        executable = executable / policy
    command = [str(executable.resolve())] + (["--states"] if states else [])
    proc = subprocess.run(command, input=encode(*args, **kwargs), text=True, capture_output=True)
    return [json.loads(line) for line in proc.stdout.splitlines()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('workload', type=Path, help='JSON workload, schema in README')
    ap.add_argument('--binary', type=Path, help='executable path; defaults to the executable matching policy')
    args = ap.parse_args()
    data = json.loads(args.workload.read_text())
    scale = math.inf if data.get('seconds_per_unit') is None else data['seconds_per_unit']
    binary = args.binary or Path(__file__).resolve().parent
    for row in run(binary, data['policy'], data['capacities'], data['initial_demands'],
                   data['trace'], data['calibration'], scale, data['horizon'],
                   Fraction(data.get('reserve', '3/40'))):
        print(json.dumps(row))


if __name__ == '__main__':
    main()
