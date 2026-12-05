#!/usr/bin/env python3
"""Static PDRF capacity/buffer calibration; standard library, optional matplotlib."""
import argparse
import bisect
import csv
import hashlib
import json
import math
import platform
import random
import statistics
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path


def floor(x):
    return x.numerator // x.denominator


def exact(x):
    return f"{x.numerator}/{x.denominator}"


def decimal(x):
    return format(float(x), '.12g')


def write_csv(path, rows):
    rows = list(rows)
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def generate(n, seed, grid, mu, sigma):
    rng = random.Random(seed)
    weights = [math.exp(-0.5 * ((ell / grid - mu) / sigma) ** 2)
               for ell in range(1, grid + 1)]
    cdf = []
    total = 0.0
    for w in weights:
        total += w
        cdf.append(total)
    demands = []
    for _ in range(n):
        dominant = rng.randrange(2)
        ell = 1 + bisect.bisect_left(cdf, rng.random() * total)
        other = rng.randrange(ell + 1)
        demands.append((ell, other) if dominant == 0 else (other, ell))
    return demands


def balance(demands, seed, tolerance=1e-13):
    """Solve sum(a/max(a,q*b) - q*b/max(a,q*b))=0 by bisection."""
    def objective(q):
        return math.fsum((a - q*b) / max(a, q*b) for a, b in demands)
    rng = random.Random(seed)
    initial = math.exp(rng.uniform(-1.0, 1.0))
    low = high = initial
    while objective(low) < 0:
        low /= 2
    while objective(high) > 0:
        high *= 2
    if low == high:
        q = low
        iterations = 0
    else:
        for iterations in range(1, 257):
            q = (low + high) / 2
            value = objective(q)
            if abs(value) <= tolerance or high - low <= tolerance * q:
                break
            if value > 0:
                low = q
            else:
                high = q
        else:
            raise RuntimeError('Capacity-ratio calibration did not converge')
    # Freeze the calibrated float as a rational. All allocation arithmetic below
    # is exact relative to this stored ratio, including boundary floors.
    ratio = F.from_float(q)
    shares = [max(F(a) / ratio, F(b)) for a, b in demands]
    pivot = max(shares)
    ratios = [pivot / ds for ds in shares]
    scaled = tuple(sum((ratios[i] * d[r] for i, d in enumerate(demands)), F(0))
                   for r in range(2))
    factor = max(scaled[0] / ratio, scaled[1])
    base = (ratio * factor, factor)
    actual_ds = [max(F(a) / base[0], F(b) / base[1]) for a, b in demands]
    assert all(max(actual_ds) / ds == ai for ds, ai in zip(actual_ds, ratios))
    assert min(base[r] / scaled[r] for r in range(2)) == 1
    normalized = tuple(sum((F(d[r]) / actual_ds[i]
                            for i, d in enumerate(demands)), F(0))
                       for r in range(2))
    relative_error = abs(float((base[0] / base[1]) / (normalized[0] / normalized[1]) - 1))
    assert relative_error < 1e-11
    return base, ratios, actual_ds, {
        'initial_capacity_ratio': initial,
        'balanced_ratio_exact': exact(ratio),
        'balanced_ratio': float(ratio),
        'bisection_iterations': iterations,
        'balance_relative_error': relative_error,
        'base_capacity_exact': [exact(v) for v in base],
        'base_capacity': [float(v) for v in base],
        'scaled_subcycle_totals_exact': [exact(v) for v in scaled],
    }


def allocation(k, base, ratios, demands):
    tasks = [floor(k * ai) for ai in ratios]
    used = tuple(sum(g * d[r] for g, d in zip(tasks, demands)) for r in range(2))
    capacity = tuple(k * b for b in base)
    residual = tuple(capacity[r] - used[r] for r in range(2))
    assert min(tasks) >= 1
    assert all(v >= 0 for v in residual)
    return tasks, used, capacity, residual


def point(k, base, ratios, demands):
    tasks, used, capacity, residual = allocation(k, base, ratios, demands)
    return {
        'k': decimal(k), 'k_exact': exact(k),
        'pivot_tasks': floor(k), 'total_tasks': sum(tasks),
        'capacity_1': decimal(capacity[0]), 'capacity_2': decimal(capacity[1]),
        'used_1': used[0], 'used_2': used[1],
        'buffer_1': decimal(residual[0]), 'buffer_2': decimal(residual[1]),
        'buffer_fraction_1': decimal(residual[0] / capacity[0]),
        'buffer_fraction_2': decimal(residual[1] / capacity[1]),
        'utilization_1': decimal(F(used[0]) / capacity[0]),
        'utilization_2': decimal(F(used[1]) / capacity[1]),
    }


def threshold_events(base, ratios, demands):
    """Every exact threshold in (1,2], with one-sided residual limits."""
    event_users = defaultdict(list)
    for i, ai in enumerate(ratios):
        for task in range(floor(ai) + 1, floor(2 * ai) + 1):
            k = F(task) / ai
            if 1 < k <= 2:
                event_users[k].append(i)
    before_tasks, before_used, _, _ = allocation(F(1), base, ratios, demands)
    rows = []
    for k in sorted(event_users):
        users = event_users[k]
        after_tasks, after_used, cap, after_residual = allocation(k, base, ratios, demands)
        expected = before_tasks.copy()
        for i in users:
            expected[i] += 1
        assert expected == after_tasks
        left = tuple(cap[r] - before_used[r] for r in range(2))
        increments = tuple(sum(demands[i][r] for i in users) for r in range(2))
        assert all(left[r] - after_residual[r] == increments[r] for r in range(2))
        rows.append({
            'k': decimal(k), 'k_exact': exact(k), 'users_incremented': ';'.join(map(str, users)),
            'number_incremented': len(users), 'capacity_1': decimal(cap[0]), 'capacity_2': decimal(cap[1]),
            'total_tasks_before': sum(before_tasks), 'total_tasks_after': sum(after_tasks),
            'buffer_left_1': decimal(left[0]), 'buffer_right_1': decimal(after_residual[0]),
            'buffer_left_2': decimal(left[1]), 'buffer_right_2': decimal(after_residual[1]),
            'fraction_left_1': decimal(left[0] / cap[0]),
            'fraction_right_1': decimal(after_residual[0] / cap[0]),
            'fraction_left_2': decimal(left[1] / cap[1]),
            'fraction_right_2': decimal(after_residual[1] / cap[1]),
            'released_from_buffer_1': increments[0], 'released_from_buffer_2': increments[1],
        })
        before_tasks, before_used = after_tasks, after_used
    return rows


def plots(out, sweep, events):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'svg.hashsalt': 'dpdrf-capacity-buffer-pilot'})
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True, constrained_layout=True)
    for r, color in [(1, '#1769aa'), (2, '#c45c18')]:
        x, y = [1.0], [100*float(sweep[0][f'buffer_fraction_{r}'])]
        for row in events:
            x.extend([float(row['k']), float(row['k'])])
            y.extend([100*float(row[f'fraction_left_{r}']), 100*float(row[f'fraction_right_{r}'])])
        axes[0].plot(x, y, color=color, label=f'Resource {r}', lw=1.1)
        axes[1].plot([float(row['k']) for row in sweep],
                     [float(row[f'buffer_{r}']) for row in sweep], color=color,
                     label=f'Resource {r}', lw=1)
    axes[0].set_ylabel('Residual capacity (%)')
    axes[0].set_title('Static capacity-to-buffer pilot: 200 fixed users, one demand set')
    axes[1].set_ylabel('Residual capacity (resource units)')
    axes[1].set_xlabel('Subcycle multiplier k (pivot has one task for 1 <= k < 2)')
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend()
        ax.axvline(1.001, color='gray', ls=':', lw=.8)
        ax.axvline(1.999, color='gray', ls=':', lw=.8)
    axes[1].set_xlim(1, 2)
    fig.savefig(out / 'capacity_buffer.svg', metadata={'Date': None})
    fig.savefig(out / 'capacity_buffer.png', dpi=160)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, default=Path('results'))
    p.add_argument('--users', type=int, default=200)
    p.add_argument('--seed', type=int, default=20261122)
    p.add_argument('--reference-grid', type=int, default=10000)
    p.add_argument('--mu', type=float, default=.5)
    p.add_argument('--sigma', type=float, default=.15)
    p.add_argument('--steps', type=int, default=1000)
    p.add_argument('--no-plots', action='store_true')
    args = p.parse_args()
    if args.users < 1 or args.reference_grid < 1 or args.steps < 1 or args.sigma <= 0:
        p.error('users, reference-grid, steps, sigma must be positive')
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    demands = generate(args.users, args.seed, args.reference_grid, args.mu, args.sigma)
    base, ratios, ds, calibration = balance(demands, args.seed + 1)
    sweep = [point(F(1) + F(j, args.steps), base, ratios, demands)
             for j in range(args.steps + 1)]
    events = threshold_events(base, ratios, demands)
    endpoints = [point(k, base, ratios, demands) for k in [F(1), F(1001, 1000), F(1999, 1000), F(2)]]
    write_csv(out / 'capacity_sweep.csv', sweep)
    write_csv(out / 'threshold_events.csv', events)
    write_csv(out / 'boundary_comparison.csv', endpoints)
    per_user = []
    for i, (d, share, ratio) in enumerate(zip(demands, ds, ratios)):
        per_user.append({
            'user_id': i, 'd_1': d[0], 'd_2': d[1],
            'ds_at_k1': decimal(share), 'ds_at_k1_exact': exact(share),
            'pivot_ratio': decimal(ratio), 'pivot_ratio_exact': exact(ratio),
            'tasks_k1_001': floor(F(1001, 1000) * ratio),
            'tasks_k1_999': floor(F(1999, 1000) * ratio),
        })
    write_csv(out / 'demands_and_ratios.csv', per_user)
    values = list(map(float, ds))
    pivot_users = [i for i, ratio in enumerate(ratios) if ratio == 1]
    summary = {
        'pilot': 'static_capacity_buffer',
        'python_version': platform.python_version(),
        'parameters': {k: v for k, v in vars(args).items() if k not in ('output', 'no_plots')},
        'calibration': calibration,
        'actual_ds_at_k1': {'mean': statistics.mean(values), 'population_sd': statistics.pstdev(values),
                            'cv': statistics.pstdev(values)/statistics.mean(values),
                            'minimum': min(values), 'maximum': max(values)},
        'pivot_user_ids': pivot_users,
        'grid_points': len(sweep), 'exact_thresholds_in_1_2': len(events),
        'thresholds_strictly_below_2': sum(F(row['k_exact']) < 2 for row in events),
        'task_increments_in_1_2': sum(row['number_incremented'] for row in events),
        'boundary_comparison': endpoints,
        'observed_grid_buffer_fraction_ranges': {
            f'resource_{r}': {
                'minimum': min(float(row[f'buffer_fraction_{r}']) for row in sweep[:-1]),
                'maximum': max(float(row[f'buffer_fraction_{r}']) for row in sweep[:-1]),
            } for r in [1, 2]},
        'exact_one_sided_ranges_for_1_le_k_lt_2': {
            f'resource_{r}': {
                'infimum': min([float(sweep[0][f'buffer_fraction_{r}'])] +
                               [float(row[f'fraction_right_{r}']) for row in events if F(row['k_exact']) < 2]),
                'supremum': max([float(sweep[0][f'buffer_fraction_{r}'])] +
                               [float(row[f'fraction_left_{r}']) for row in events]),
            } for r in [1, 2]},
        'assertions': ['capacity balance relative error < 1e-11',
                       'exact base k = 1', 'all sampled allocations feasible and positive',
                       'dominant-share ratios invariant under common capacity scaling',
                       'every enumerated threshold matches exact allocation task changes',
                       'residual drop equals the resource demand of incremented tasks'],
    }
    summary['sha256'] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in sorted(out.glob('*.csv'))}
    if not args.no_plots:
        plots(out, sweep, events)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
