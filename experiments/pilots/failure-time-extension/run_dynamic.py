#!/usr/bin/env python3
"""Repeated exact-allocation DPDRF trajectories for the low-buffer pilot."""
import argparse
import bisect
import csv
import hashlib
import heapq
import json
import math
import random
import statistics
import time
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path


@dataclass
class User:
    d: tuple
    weight: int
    tasks: int = 0


def load_inputs(directory, k):
    summary = json.loads((directory / 'summary.json').read_text())
    ratio = F(summary['calibration']['balanced_ratio_exact'])
    capacities = tuple(F(v) * k for v in summary['calibration']['base_capacity_exact'])
    with (directory / 'demands_and_ratios.csv').open() as f:
        demands = [(int(r['d_1']), int(r['d_2'])) for r in csv.DictReader(f)]
    return summary, ratio, capacities, demands


def weight(d, ratio):
    # ds_i = weight_i / (ratio.numerator * capacity_2).
    return max(d[0] * ratio.denominator, d[1] * ratio.numerator)


def full_pdrf(users, capacities):
    totals = [sum((F(u.d[r], u.weight) for u in users.values()), F(0)) for r in range(2)]
    target = min(capacities[r] / totals[r] for r in range(2) if totals[r])
    pivot_weight = max(u.weight for u in users.values())
    k = target / pivot_weight
    if k < 1:
        return target, k, None
    counts = {i: target.numerator // (target.denominator * u.weight) for i, u in users.items()}
    used = [sum(counts[i] * u.d[r] for i, u in users.items()) for r in range(2)]
    assert min(counts.values()) >= 1
    assert all(used[r] <= capacities[r] for r in range(2))
    return target, k, counts


def sampler(parameters, rng):
    grid, mu, sigma = parameters['reference_grid'], parameters['mu'], parameters['sigma']
    cdf, total = [], 0.0
    for ell in range(1, grid + 1):
        total += math.exp(-.5 * ((ell / grid - mu) / sigma) ** 2)
        cdf.append(total)
    def draw():
        dominant = rng.randrange(2)
        ell = 1 + bisect.bisect_left(cdf, rng.random() * total)
        other = rng.randrange(ell + 1)
        return (ell, other) if dominant == 0 else (other, ell)
    return draw


def trial(run, args, static, ratio, capacities, demands):
    arrival_rng = random.Random(args.seed + 4 * run)
    demand_rng = random.Random(args.seed + 4 * run + 1)
    duration_rng = random.Random(args.seed + 4 * run + 2)
    draw = sampler(static['parameters'], demand_rng)
    users = {i: User(d, weight(d, ratio)) for i, d in enumerate(demands)}
    target, k, counts = full_pdrf(users, capacities)
    assert k == F(args.k)
    for i, g in counts.items():
        users[i].tasks = g
    used = [sum(u.tasks * u.d[r] for u in users.values()) for r in range(2)]
    caps_float = list(map(float, capacities))
    capacity_floor = [v.numerator // v.denominator for v in capacities]
    departures = [(duration_rng.expovariate(args.departure_rate), i) for i in users]
    heapq.heapify(departures)
    next_id = len(users)
    next_arrival = arrival_rng.expovariate(args.arrival_rate)
    now = interval_start = 0.0
    interval_integral, total_integral = [0., 0.], [0., 0.]
    intervals, attempts = [], []
    arrivals = departed = buffered = zero_proposals = successful = task_starts = task_stops = 0
    initial_n = min_n = max_n = len(users)
    interval_n_start = initial_n
    interval_buffer_start = [1 - used[r] / caps_float[r] for r in range(2)]
    failed = False
    wall_censored = False
    progress_wall = time.monotonic()

    def advance(t):
        nonlocal now
        dt = t - now
        assert dt >= 0
        observer = getattr(args, 'observe', None)
        if observer is not None:
            observer(now, t, used)
        event_observer = getattr(args, 'event_observe', None)
        if event_observer is not None:
            event_observer(now, t, used, arrivals, departed)
        for r in range(2):
            reward = dt * used[r] / caps_float[r]
            interval_integral[r] += reward
            total_integral[r] += reward
        now = t

    def close_interval(ending):
        duration = now - interval_start
        assert duration > 0
        intervals.append({
            'run': run, 'interval': len(intervals), 'start': interval_start,
            'end': now, 'duration': duration, 'ending': ending,
            'completed': int(ending != 'censored'),
            'users_at_start': interval_n_start, 'users_before_end': len(users),
            'start_buffer_fraction_1': interval_buffer_start[0],
            'start_buffer_fraction_2': interval_buffer_start[1],
            'end_buffer_fraction_1': 1 - used[0] / caps_float[0],
            'end_buffer_fraction_2': 1 - used[1] / caps_float[1],
            'integrated_utilization_1': interval_integral[0],
            'integrated_utilization_2': interval_integral[1],
            'average_utilization_1': interval_integral[0] / duration,
            'average_utilization_2': interval_integral[1] / duration,
        })

    while True:
        if now > 0 and (arrivals + departed) % 1024 == 0:
            wall_now = time.monotonic()
            if wall_now - progress_wall >= 15 and getattr(args, 'wall_deadline', None):
                print(f"progress run={run}: simulated_time={now:.1f}, arrivals={arrivals}, "
                      f"recomputations={successful}, max_users={max_n}", flush=True)
                progress_wall = wall_now
            if getattr(args, 'wall_deadline', None) and wall_now >= args.wall_deadline:
                wall_censored = True
                close_interval('censored')
                break
        departure_time = departures[0][0] if departures else math.inf
        t = min(next_arrival, departure_time)
        if t > args.horizon:
            advance(args.horizon)
            close_interval('censored')
            break
        advance(t)
        if departure_time <= next_arrival:
            _, i = heapq.heappop(departures)
            u = users.pop(i)
            for r in range(2):
                used[r] -= u.tasks * u.d[r]
            departed += 1
        else:
            arrivals += 1
            d = draw()
            new = User(d, weight(d, ratio))
            new.tasks = target.numerator // (target.denominator * new.weight)
            if new.tasks >= 1 and all(used[r] + new.tasks * d[r] <= capacity_floor[r] for r in range(2)):
                users[next_id] = new
                for r in range(2):
                    used[r] += new.tasks * d[r]
                buffered += 1
            else:
                zero_proposals += int(new.tasks == 0)
                candidate = dict(users)
                candidate[next_id] = new
                new_target, new_k, new_counts = full_pdrf(candidate, capacities)
                ok = new_counts is not None
                close_interval('success' if ok else 'failure')
                starts = stops = 0
                if ok:
                    starts = new_counts[next_id]
                    for i, u in users.items():
                        change = new_counts[i] - u.tasks
                        starts += max(0, change)
                        stops += max(0, -change)
                attempts.append({
                    'run': run, 'attempt': len(attempts), 'time': now,
                    'success': int(ok), 'users_in_candidate': len(candidate),
                    'new_d_1': d[0], 'new_d_2': d[1], 'proposed_tasks': new.tasks,
                    'computed_k': float(new_k),
                    'computed_k_exact': f'{new_k.numerator}/{new_k.denominator}',
                    'starts_applied': starts, 'stops_applied': stops,
                })
                if not ok:
                    failed = True
                    break
                users = candidate
                for i, u in users.items():
                    u.tasks = new_counts[i]
                used = [sum(u.tasks * u.d[r] for u in users.values()) for r in range(2)]
                target = new_target
                successful += 1
                task_starts += starts
                task_stops += stops
                interval_start = now
                interval_integral = [0., 0.]
                interval_n_start = len(users)
                interval_buffer_start = [1 - used[r] / caps_float[r] for r in range(2)]
            heapq.heappush(departures, (now + duration_rng.expovariate(args.departure_rate), next_id))
            next_id += 1
            next_arrival = now + arrival_rng.expovariate(args.arrival_rate)
        min_n = min(min_n, len(users))
        max_n = max(max_n, len(users))
        assert all(0 <= used[r] <= capacity_floor[r] for r in range(2))

    assert arrivals == buffered + successful + int(failed)
    assert initial_n + arrivals - int(failed) - departed == len(users)
    assert len(attempts) == successful + int(failed)
    assert math.isclose(sum(x['duration'] for x in intervals), now, abs_tol=1e-10)
    assert all(math.isclose(sum(x[f'integrated_utilization_{r+1}'] for x in intervals),
                            total_integral[r], rel_tol=1e-10, abs_tol=1e-8) for r in range(2))
    return {
        'run': run, 'arrival_seed': args.seed + 4 * run,
        'demand_seed': args.seed + 4 * run + 1, 'duration_seed': args.seed + 4 * run + 2,
        'observed_duration': now, 'failed': int(failed), 'wall_censored': int(wall_censored),
        'stop_reason': 'service_failure' if failed else ('wall_limit' if wall_censored else 'horizon'),
        'arrivals': arrivals,
        'departures': departed, 'buffered_arrivals': buffered,
        'full_attempts': len(attempts), 'successful_recomputations': successful,
        'zero_task_proposals': zero_proposals, 'users_at_end': len(users),
        'minimum_users': min_n, 'maximum_users': max_n,
        'applied_recomputation_starts': task_starts, 'applied_recomputation_stops': task_stops,
        'integrated_utilization_1': total_integral[0], 'integrated_utilization_2': total_integral[1],
        'average_utilization_1': total_integral[0]/now,
        'average_utilization_2': total_integral[1]/now,
        'attempts_per_time': len(attempts)/now,
    }, intervals, attempts


def csv_file(path, rows):
    if not rows:
        return
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def quantile(values, p):
    values = sorted(values)
    x = (len(values) - 1) * p
    i = int(x)
    return values[i] + (x - i) * (values[min(i+1, len(values)-1)] - values[i])


def describe(values):
    if not values:
        return None
    return {'n': len(values), 'mean': statistics.mean(values),
            'population_sd': statistics.pstdev(values),
            'q10': quantile(values,.1), 'median': quantile(values,.5), 'q90': quantile(values,.9),
            'minimum': min(values), 'maximum': max(values)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--static-results', type=Path,
                   default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    p.add_argument('--output', type=Path, default=Path('results'))
    p.add_argument('--k', default='1.999')
    p.add_argument('--arrival-rate', type=float, default=200.)
    p.add_argument('--departure-rate', type=float, default=1.)
    p.add_argument('--horizon', type=float, default=100.)
    p.add_argument('--runs', type=int, default=32)
    p.add_argument('--seed', type=int, default=20261123)
    args = p.parse_args()
    if min(args.arrival_rate,args.departure_rate,args.horizon,args.runs)<=0 or F(args.k)<1:
        p.error('rates, horizon, runs must be positive and k must be >=1')
    static, ratio, capacities, demands = load_inputs(args.static_results,F(args.k))
    start = time.perf_counter()
    runs, intervals, attempts = [], [], []
    for rep in range(args.runs):
        run, its, ats = trial(rep,args,static,ratio,capacities,demands)
        runs.append(run); intervals.extend(its); attempts.extend(ats)
        print(f"run {rep+1}/{args.runs}: attempts={run['full_attempts']}, "
              f"buffered={run['buffered_arrivals']}, failed={run['failed']}",flush=True)
    args.output.mkdir(parents=True,exist_ok=True)
    csv_file(args.output/'runs.csv',runs)
    csv_file(args.output/'intervals.csv',intervals)
    csv_file(args.output/'attempts.csv',attempts)
    duration=sum(x['observed_duration'] for x in runs)
    narrivals=sum(x['arrivals'] for x in runs)
    nattempts=len(attempts)
    completed=[x for x in intervals if x['completed']]
    censored=[x for x in intervals if not x['completed']]
    boot_rng=random.Random(args.seed+1000000)
    rates=[]
    for _ in range(2000):
        selected=[runs[boot_rng.randrange(len(runs))] for _ in runs]
        rates.append(sum(x['full_attempts'] for x in selected)/sum(x['observed_duration'] for x in selected))
    summary={
        'parameters':{'k':args.k,'arrival_rate':args.arrival_rate,'departure_rate':args.departure_rate,
                      'mean_session_duration':1/args.departure_rate,'horizon':args.horizon,
                      'runs':args.runs,'seed':args.seed,'initial_users':len(demands)},
        'source_csv_sha256': {name:hashlib.sha256((args.static_results/name).read_bytes()).hexdigest()
                              for name in ['demands_and_ratios.csv','boundary_comparison.csv']},
        'observed_duration':duration,'arrivals':narrivals,'full_attempts':nattempts,
        'successful_recomputations':sum(x['successful_recomputations'] for x in runs),
        'service_failures':sum(x['failed'] for x in runs),
        'censored_runs':sum(1-x['failed'] for x in runs),
        'buffered_arrival_fraction':sum(x['buffered_arrivals'] for x in runs)/narrivals,
        'attempts_per_time':nattempts/duration,
        'observed_time_per_attempt':duration/nattempts if nattempts else None,
        'run_cluster_bootstrap_95_attempt_rate': [quantile(rates,.025),quantile(rates,.975)],
        'per_run_attempt_rate':describe([x['attempts_per_time'] for x in runs]),
        'completed_interval_durations':describe([x['duration'] for x in completed]),
        'right_censored_interval_durations':describe([x['duration'] for x in censored]),
        'completed_interval_utilization':{f'resource_{r}':describe([x[f'average_utilization_{r}'] for x in completed])
                                          for r in (1,2)},
        'pooled_observed_utilization':{f'resource_{r}':sum(x[f'integrated_utilization_{r}'] for x in runs)/duration
                                      for r in (1,2)},
        'recomputation_applied_operations':describe([x['starts_applied']+x['stops_applied'] for x in attempts if x['success']]),
        'zero_task_proposals':sum(x['zero_task_proposals'] for x in runs),
        'elapsed_wall_seconds':time.perf_counter()-start,
        'validation':['exact Fraction allocation targets and final-task rounding',
                      'integer resource-feasibility checks at every event',
                      'arrival and population accounting per run',
                      'interval durations sum to observed time',
                      'interval utilization integrals sum to run integrals'],
    }
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
