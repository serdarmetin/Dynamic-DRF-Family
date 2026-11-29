#!/usr/bin/env python3
"""Small deterministic correctness fixtures, not performance experiments."""
import importlib.util
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path
from run_c import run, KEYS

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / 'implementations/python'
sys.path.insert(0, str(REFERENCE))
import scheduling_reference as timed
from run_comparison import module
engine = module(ROOT / 'experiments/failure-time-extension/run_dynamic.py', 'c_check_engine')
ORIGINAL_EXTENDED = timed.extended


def oracle(policy, caps, demands, trace, calibration, scale, horizon, reserve):
    timed.extended = ORIGINAL_EXTENDED
    p = timed.Timed('dpdrf' if policy == 'dpdrf' else 'drf',
                    engine, caps[0] / caps[1], caps, demands, calibration,
                    scale, policy != 'nrdrf', reserve)
    states, index = [], 0
    while True:
        p.dispatch()
        ext = trace[index][0] if index < len(trace) else math.inf
        t = min(ext, p.done, horizon)
        if t == horizon:
            p.advance(t)
            break
        if ext <= p.done:
            p.external(trace[index]); index += 1; tag = 'external'
        else:
            p.complete(); tag = 'completion'
        states.append(dict(type=tag, time=p.now, used=p.used.copy(),
                           counts=[[i, u.tasks] for i, u in sorted(p.users.items())]))
        if p.failed:
            break
    summary, users = p.finish(p.now)
    summary.update(used=p.used.copy(), horizon=p.now)
    return summary, users, states


def close(a, b):
    if a is None or b is None:
        assert a is b, (a, b)
        return
    assert math.isclose(a, b, rel_tol=2e-10, abs_tol=2e-12), (a, b)


def main():
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument('bin_dir', nargs='?', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--sanitize', action='store_true')
    args = parser.parse_args()
    bin_dir = args.bin_dir
    cases = [
        ('ties', (12, 12), [(1, 1), (1, 1), (3, 2)], [], 1.),
        ('departure_drop', (24, 24), [(1, 1)] * 3,
         [(0.3, 'departure', 0, (0, 0))], 1.),
        ('arrival_reset', (12, 12), [(1, 1), (2, 2)],
         [(0.3, 'arrival', 2, (1, 2)), (0.4, 'arrival', 3, (2, 1))], 1.),
        ('arrivals_during_fill', (30, 40), [(1, 3), (3, 1)],
         [(0.001, 'arrival', 2, (2, 1)), (0.001, 'arrival', 3, (1, 2)),
          (0.002, 'departure', 0, (0, 0)), (0.02, 'departure', 3, (0, 0))], 1.),
        ('depart_before_dispatch', (20, 20), [(1, 1), (2, 1)],
         [(0.001, 'arrival', 2, (1, 1)), (0.001, 'departure', 2, (0, 0))], 1.),
        ('empty_then_return', (20, 20), [(1, 1)],
         [(0.2, 'departure', 0, (0, 0)), (0.4, 'arrival', 1, (2, 1))], 1.),
        ('initial_failure', (2, 2), [(2, 1), (1, 2)], [], 1.),
        ('late_failure', (5, 5), [(1, 1)],
         [(0.3, 'arrival', 1, (6, 1))], 1.),
        ('zero_resource', (12, 15), [(0, 2), (3, 0)],
         [(0.2, 'arrival', 2, (0, 1)), (0.5, 'departure', 0, (0, 0))], 1.),
        ('rational_boundary', (F(121, 10), F(77, 5)), [(1, 2), (2, 1)],
         [(0.2, 'arrival', 2, (1, 1)), (0.4, 'departure', 1, (0, 0))], 1.),
        ('unfinished_initial', (100, 100), [(1, 1), (2, 1)],
         [(0.001, 'arrival', 2, (3, 2))], 0.005),
        ('event_horizon', (12, 12), [(1, 1)],
         [(1., 'arrival', 1, (1, 2))], 1.),
        ('exact_completion_tie', (20, 20), [(1, 1)],
         [(0.01, 'arrival', 1, (1, 2)), (0.02, 'departure', 0, (0, 0))], 1.),
        ('large_exact_weights', (F(1000000000000000003, 100000000000000001),
                                 F(1000000000000000007, 100000000000000001)),
         [(1, 1), (2, 1)], [(0.1, 'arrival', 2, (1, 2))], 1.),
    ]
    calibration = {'by_population': {str(n): dict(zip(KEYS, vals)) for n, vals in [
        (1, (0.01, 0.003, 0.005, 0.002, 0.002)),
        (3, (0.025, 0.004, 0.009, 0.003, 0.003)),
        (8, (0.06, 0.006, 0.02, 0.005, 0.005))]}}
    checked = 0
    for name, caps, demands, trace, horizon in cases:
        caps = tuple(map(F, caps))
        for scale in (math.inf, 1.):
            for policy, reserve in [('dpdrf', F(0)), ('dpdrf', F(3, 40)),
                                     ('nrdrf', F(0)), ('rdrf', F(0))]:
                label = (name, scale, policy, str(reserve))
                try:
                    suffix = '-sanitize' if args.sanitize else ''
                    binary = bin_dir / (policy + suffix)
                    records = run(binary, policy, caps, demands, trace, calibration,
                                  scale, horizon, reserve, states=True)
                    expected, users, states = oracle(policy, caps, demands, trace,
                                                    calibration, scale, horizon, reserve)
                    actual_states = [r for r in records if r['type'] in ('external', 'completion')]
                    assert len(states) == len(actual_states), (len(states), len(actual_states))
                    for a, b in zip(states, actual_states):
                        assert a['type'] == b['type'] and a['used'] == b['used'] and a['counts'] == b['counts'], (a, b)
                        close(a['time'], b['time'])
                    fulls = [r for r in records if r['type'] == 'full_completed']
                    assert len(fulls) == len(expected['full_records'])
                    for a, b in zip(expected['full_records'], fulls):
                        close(a['time'], b['time'])
                        for key in ('area', 'residual_percent'):
                            for x, y in zip(a[key], b[key]): close(x, y)
                    summary = next(r for r in records if r['type'] == 'summary')
                    for k in ('used', 'failed', 'initial_completed', 'full_attempts', 'full_completions',
                              'drf_steps', 'starts_excluding_initial', 'initial_starts',
                              'scheduler_stops', 'departure_stops', 'max_pending_events'):
                        assert expected[k] == summary[k], (k, expected[k], summary[k])
                    for k in ('horizon', 'controller_busy_percent'):
                        close(expected[k], summary[k])
                    for a, b in zip(expected['utilization_percent'], summary['utilization_percent']): close(a, b)
                    rows = {r['user_id']: r for r in records if r['type'] == 'user'}
                    assert len(rows) == len(users)
                    for a in users:
                        b = rows[a['user_id']]
                        for k in ('integrated_tasks', 'integrated_share', 'zero_service_duration', 'end', 'arrival'):
                            close(a[k], b[k])
                        for k in ('terminal_tasks', 'completed'): assert a[k] == b[k]
                        if a['waiting_to_first'] is None: assert b['waiting_to_first'] is None
                        else: close(a['waiting_to_first'], b['waiting_to_first'])
                    if policy in ('rdrf', 'nrdrf'): assert summary['departure_resets'] == 0
                    if name == 'departure_drop' and policy == 'dpdrf': assert summary['departure_resets'] > 0
                except Exception:
                    print('FAILED fixture:', label, file=sys.stderr)
                    raise
                checked += 1
    # Invalid inputs must fail rather than silently corrupt the trace.
    import subprocess
    binary = bin_dir / ('nrdrf' + ('-sanitize' if args.sanitize else ''))
    for text in ('bad header\n', 'SCHEDULER_C_V2\n0 10\n0\n1 1\n1 0 0 0 0 0\n1 0\n1 1\n'):
        assert subprocess.run([binary], input=text, text=True, capture_output=True).returncode != 0
    print(json.dumps({'deterministic_comparisons': checked, 'state_by_state_match': True,
                      'service_and_operation_counts_match': True, 'drf_departure_resets': 0,
                      'workload_sweeps': False, 'timing_benchmarks': False}))


if __name__ == '__main__':
    main()

