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


def encode(policy, caps, demands, trace, calibration, scale, horizon,
           reserve=Fraction(3, 40)):
    if scale <= 0 or math.isnan(scale):
        raise ValueError('scale must be positive; infinity means instantaneous')
    lines = ['DPDRF_C_V1 ' + policy,
             ' '.join(str(Fraction(c)) for c in caps), str(Fraction(reserve)),
             format(horizon, '.17g') + ' ' + str(len(calibration['by_population']))]
    for n, costs in sorted(calibration['by_population'].items(), key=lambda x: int(x[0])):
        lines.append(str(n) + ' ' + ' '.join(format(costs[k] / scale, '.17g') for k in KEYS))
    lines.append(f'{len(demands)} {len(trace)}')
    lines.extend(f'{d[0]} {d[1]}' for d in demands)
    for t, kind, i, d in trace:
        lines.append(f'{t:.17g} {dict(arrival="A", departure="D")[kind]} {i} {d[0]} {d[1]}')
    return '\n'.join(lines) + '\n'


def run(binary, *args, states=False, **kwargs):
    command = [str(Path(binary).resolve())] + (['--states'] if states else [])
    proc = subprocess.run(command, input=encode(*args, **kwargs), text=True,
                          capture_output=True, check=True, timeout=30)
    return [json.loads(line) for line in proc.stdout.splitlines()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('workload', type=Path, help='JSON workload, schema in README')
    ap.add_argument('--binary', type=Path, default=Path(__file__).with_name('dpdrf'))
    ap.add_argument('--states', action='store_true')
    args = ap.parse_args()
    data = json.loads(args.workload.read_text())
    scale = math.inf if data.get('seconds_per_unit') is None else data['seconds_per_unit']
    for row in run(args.binary, data['policy'], data['capacities'], data['initial_demands'],
                   data['trace'], data['calibration'], scale, data['horizon'],
                   Fraction(data.get('reserve', '3/40')), states=args.states):
        print(json.dumps(row, allow_nan=False))


if __name__ == '__main__':
    main()
