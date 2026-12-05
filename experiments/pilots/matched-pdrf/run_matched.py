#!/usr/bin/env python3
"""Matched arrival-only, departure-triggered, and fresh-PDRF pilot.

All full allocations use the unchanged exact Fraction kernel from the retained
failure-time engine. Simulated clocks exclude computation time. No heuristic.
"""
import argparse
import csv
import hashlib
import heapq
import importlib.util
import json
import math
import random
import statistics
import sys
import time
import zipfile
from fractions import Fraction as F
from pathlib import Path


POLICIES = ('arrival_only', 'dpdrf_10pct', 'fresh_pdrf')


def load_engine(path):
    spec = importlib.util.spec_from_file_location('matched_engine', path)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    return engine


class Moments:
    def __init__(self):
        self.n = 0
        self.mean = self.m2 = 0.0

    def add(self, value):
        self.n += 1
        delta = value - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (value - self.mean)

    def summary(self):
        return {'n': self.n, 'mean': self.mean if self.n else None,
                'population_sd': math.sqrt(max(0., self.m2 / self.n)) if self.n else None}


class Policy:
    def __init__(self, name, run, engine, ratio, capacities, demands):
        self.name, self.run, self.engine, self.ratio = name, run, engine, ratio
        self.capacities = capacities
        self.cap_float = tuple(map(float, capacities))
        self.cap_floor = tuple(int(c) for c in capacities)
        self.users = {i: engine.User(d, engine.weight(d, ratio)) for i, d in enumerate(demands)}
        self.target, self.initial_k, counts = engine.full_pdrf(self.users, capacities)
        assert counts is not None
        for i, count in counts.items():
            self.users[i].tasks = count
        self.used = [sum(u.tasks * u.d[r] for u in self.users.values()) for r in range(2)]
        self.reference = self.used.copy()
        self.initial_tasks = sum(counts.values())
        self.initial_n = len(demands)
        self.now = self.interval_start = 0.
        self.area = [0., 0.]
        self.interval_area = [0., 0.]
        self.failed = False
        self.failure_trigger = ''
        self.events = self.arrivals = self.departures = self.buffered = 0
        self.attempts = self.successes = self.arrival_attempts = self.departure_attempts = 0
        self.starts = self.stops = self.direct_starts = self.direct_stops = 0
        self.incumbent_starts = self.incumbent_stops = 0
        self.kernel_cpu_ns = self.event_cpu_ns = 0
        self.minimum_n = self.maximum_n = len(demands)
        self.interval_count = self.completed_count = 0
        self.interval_duration_sum = 0.
        self.interval_area_sum = [0., 0.]
        self.durations = Moments()
        self.interval_utilization = [Moments(), Moments()]
        self.pending = []

    def advance(self, t):
        if self.failed:
            return
        dt = t - self.now
        assert dt >= 0
        for r in range(2):
            increment = dt * self.used[r] / self.cap_float[r]
            self.area[r] += increment
            self.interval_area[r] += increment
        self.now = t

    def close_interval(self, ending, completed):
        duration = self.now - self.interval_start
        # A horizon can coincide with a reset; do not manufacture a zero-age interval.
        if duration == 0 and not completed:
            return
        assert duration > 0
        row = {'run': self.run, 'policy': self.name, 'interval': self.interval_count,
               'start': self.interval_start, 'end': self.now, 'duration': duration,
               'ending': ending, 'completed': int(completed)}
        for r in range(2):
            row[f'integrated_utilization_{r+1}'] = self.interval_area[r]
            row[f'average_utilization_{r+1}'] = self.interval_area[r] / duration
            self.interval_area_sum[r] += self.interval_area[r]
            if completed:
                self.interval_utilization[r].add(self.interval_area[r] / duration)
        self.interval_duration_sum += duration
        self.interval_count += 1
        if completed:
            self.completed_count += 1
            self.durations.add(duration)
        self.pending.append(('intervals', row))

    def step(self, event):
        if self.failed:
            return
        t, kind, user_id, d = event
        self.advance(t)
        started = time.process_time_ns()
        self.events += 1
        trigger = ''
        if kind == 'departure':
            old = self.users.pop(user_id)
            for r in range(2):
                self.used[r] -= old.tasks * old.d[r]
            self.direct_stops += old.tasks
            self.departures += 1
            if self.users:
                if self.name == 'fresh_pdrf':
                    trigger = 'fresh_departure'
                elif self.name == 'dpdrf_10pct' and all(
                        10 * self.used[r] < 9 * self.reference[r]
                        for r in range(2) if self.reference[r] > 0):
                    trigger = 'utilization_drop'
        else:
            self.arrivals += 1
            new = self.engine.User(d, self.engine.weight(d, self.ratio))
            proposal = self.target.numerator // (self.target.denominator * new.weight)
            if self.name != 'fresh_pdrf' and proposal >= 1 and all(
                    self.used[r] + proposal * d[r] <= self.cap_floor[r] for r in range(2)):
                new.tasks = proposal
                self.users[user_id] = new
                self.buffered += 1
                self.direct_starts += proposal
                for r in range(2):
                    self.used[r] += proposal * d[r]
            else:
                self.users[user_id] = new  # zero old count in the full candidate
                trigger = 'fresh_arrival' if self.name == 'fresh_pdrf' else 'arrival_fit'
        if trigger:
            self.attempts += 1
            if kind == 'arrival':
                self.arrival_attempts += 1
            else:
                self.departure_attempts += 1
            before = self.used.copy()
            kernel_start = time.process_time_ns()
            target, k, counts = self.engine.full_pdrf(self.users, self.capacities)
            self.kernel_cpu_ns += time.process_time_ns() - kernel_start
            ok = counts is not None
            self.close_interval(trigger if ok else 'failure_' + trigger, True)
            starts = stops = inc_starts = inc_stops = 0
            if ok:
                for i, u in self.users.items():
                    change = counts[i] - u.tasks
                    starts += max(change, 0)
                    stops += max(-change, 0)
                    if kind == 'departure' or i != user_id:
                        inc_starts += max(change, 0)
                        inc_stops += max(-change, 0)
                    u.tasks = counts[i]
                self.used = [sum(u.tasks * u.d[r] for u in self.users.values()) for r in range(2)]
                self.target = target
                self.reference = self.used.copy()
                self.successes += 1
                self.starts += starts
                self.stops += stops
                self.incumbent_starts += inc_starts
                self.incumbent_stops += inc_stops
                self.interval_start = self.now
                self.interval_area = [0., 0.]
            else:
                self.failed = True
                self.failure_trigger = kind
                if kind == 'arrival':
                    self.users.pop(user_id)
            row = {'run': self.run, 'policy': self.name, 'attempt': self.attempts,
                   'event_index': self.events, 'time': self.now, 'trigger': trigger,
                   'success': int(ok), 'computed_k': float(k),
                   'starts': starts, 'stops': stops,
                   'incumbent_starts': inc_starts, 'incumbent_stops': inc_stops}
            for r in range(2):
                row[f'utilization_before_{r+1}'] = before[r] / self.cap_float[r]
                row[f'utilization_after_{r+1}'] = self.used[r] / self.cap_float[r]
            self.pending.append(('attempts', row))
        self.minimum_n = min(self.minimum_n, len(self.users))
        self.maximum_n = max(self.maximum_n, len(self.users))
        assert all(0 <= self.used[r] <= self.cap_floor[r] for r in range(2))
        self.event_cpu_ns += time.process_time_ns() - started

    def metrics(self):
        failed_arrival = int(self.failed and self.failure_trigger == 'arrival')
        assert self.initial_n + self.arrivals - failed_arrival - self.departures == len(self.users)
        assert self.arrivals == self.buffered + self.arrival_attempts
        assert self.attempts == self.successes + int(self.failed)
        return {'run': self.run, 'policy': self.name, 'observed_duration': self.now,
                'failed': int(self.failed), 'failure_trigger': self.failure_trigger,
                'events': self.events, 'arrivals': self.arrivals, 'departures': self.departures,
                'buffered_arrivals': self.buffered, 'full_attempts': self.attempts,
                'successful_recomputations': self.successes,
                'arrival_attempts': self.arrival_attempts, 'departure_attempts': self.departure_attempts,
                'initial_tasks': self.initial_tasks,
                'recomputation_starts': self.starts, 'recomputation_stops': self.stops,
                'direct_arrival_starts': self.direct_starts, 'direct_departure_stops': self.direct_stops,
                'incumbent_recomputation_starts': self.incumbent_starts,
                'incumbent_recomputation_stops': self.incumbent_stops,
                'all_postinitialization_starts': self.starts + self.direct_starts,
                'all_postinitialization_stops': self.stops + self.direct_stops,
                'full_kernel_cpu_seconds': self.kernel_cpu_ns / 1e9,
                'policy_event_cpu_seconds': self.event_cpu_ns / 1e9,
                'integrated_utilization_1': self.area[0], 'integrated_utilization_2': self.area[1],
                'average_utilization_1': self.area[0] / self.now if self.now else None,
                'average_utilization_2': self.area[1] / self.now if self.now else None,
                'minimum_users': self.minimum_n, 'maximum_users': self.maximum_n}

    def finish(self, horizon):
        if not self.failed:
            self.advance(horizon)
            self.close_interval('censored', False)
        assert math.isclose(self.interval_duration_sum, self.now, rel_tol=1e-10, abs_tol=1e-9)
        for r in range(2):
            assert math.isclose(self.interval_area_sum[r], self.area[r], rel_tol=1e-10, abs_tol=1e-8)
        return self.metrics()


def event_stream(engine, static, demands, run, seed, arrival_rate, departure_rate, horizon):
    arrivals = random.Random(seed + 4 * run)
    demand_rng = random.Random(seed + 4 * run + 1)
    durations = random.Random(seed + 4 * run + 2)
    draw = engine.sampler(static['parameters'], demand_rng)
    active = dict(enumerate(demands))
    heap = [(durations.expovariate(departure_rate), i) for i in active]
    heapq.heapify(heap)
    next_id = len(demands)
    next_arrival = arrivals.expovariate(arrival_rate)
    while True:
        departure = heap[0][0] if heap else math.inf
        t = min(next_arrival, departure)
        if t > horizon:
            return
        if departure <= next_arrival:
            _, user_id = heapq.heappop(heap)
            yield t, 'departure', user_id, active.pop(user_id)
        else:
            d = draw()
            yield t, 'arrival', next_id, d
            active[next_id] = d
            heapq.heappush(heap, (t + durations.expovariate(departure_rate), next_id))
            next_id += 1
            next_arrival = t + arrivals.expovariate(arrival_rate)


def write_csv(path, rows):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def aggregate(rows):
    result = {}
    for name in POLICIES:
        sample = [row for row in rows if row['policy'] == name]
        duration = sum(row['observed_duration'] for row in sample)
        attempts = sum(row['full_attempts'] for row in sample)
        success = sum(row['successful_recomputations'] for row in sample)
        operations = sum(row['recomputation_starts'] + row['recomputation_stops'] for row in sample)
        result[name] = {'runs': len(sample), 'observed_duration': duration,
                        'failures': sum(row['failed'] for row in sample),
                        'full_attempts': attempts, 'successful_recomputations': success,
                        'attempts_per_time': attempts / duration,
                        'events_per_attempt': sum(row['events'] for row in sample) / attempts if attempts else None,
                        'pooled_utilization': [sum(row[f'integrated_utilization_{r+1}'] for row in sample) / duration for r in range(2)],
                        'recomputation_operations': operations,
                        'mean_operations_per_success': operations / success if success else None,
                        'incumbent_recomputation_operations': sum(row['incumbent_recomputation_starts'] + row['incumbent_recomputation_stops'] for row in sample),
                        'all_postinitialization_operations': sum(row['all_postinitialization_starts'] + row['all_postinitialization_stops'] for row in sample),
                        'full_kernel_cpu_seconds': sum(row['full_kernel_cpu_seconds'] for row in sample),
                        'policy_event_cpu_seconds': sum(row['policy_event_cpu_seconds'] for row in sample)}
    return result


def main():
    root = Path(__file__).resolve().parents[3] / 'experiments'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', type=Path, default=root / 'pilots/failure-time-extension/run_dynamic.py')
    parser.add_argument('--static-results', type=Path, default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--runs', type=int, default=4)
    parser.add_argument('--horizon', type=float, default=100.)
    parser.add_argument('--arrival-rate', type=float, default=200.)
    parser.add_argument('--departure-rate', type=float, default=1.)
    parser.add_argument('--seed', type=int, default=20261123)
    parser.add_argument('--k', default='1.999')
    args = parser.parse_args()
    assert args.runs > 0 and args.horizon > 0 and args.arrival_rate > 0 and args.departure_rate > 0
    args.output.mkdir(parents=True, exist_ok=True)
    engine = load_engine(args.engine)
    static, ratio, capacities, demands = engine.load_inputs(args.static_results, F(args.k))
    files = {}
    writers = {}
    def emit(name, row):
        if name not in files:
            files[name] = (args.output / (name + '.csv')).open('w', newline='')
            writers[name] = csv.DictWriter(files[name], fieldnames=list(row))
            writers[name].writeheader()
        writers[name].writerow(row)
    def flush(policy):
        for kind, row in policy.pending:
            emit(kind, row)
        policy.pending.clear()
    rows, common_rows, trace_hashes, moments = [], [], [], []
    started = time.perf_counter()
    for run in range(args.runs):
        policies = [Policy(name, run, engine, ratio, capacities, demands) for name in POLICIES]
        common = None
        digest = hashlib.sha256()
        last_progress = time.perf_counter()
        for event_index, event in enumerate(event_stream(engine, static, demands, run, args.seed,
                args.arrival_rate, args.departure_rate, args.horizon), 1):
            t, kind, user_id, d = event
            digest.update(f'{t.hex()}|{kind}|{user_id}|{d[0]}|{d[1]}\n'.encode())
            # Rotate execution order to avoid assigning one policy a fixed timing position.
            offset = event_index % len(policies)
            for policy in policies[offset:] + policies[:offset]:
                policy.step(event)
            if common is None and any(policy.failed for policy in policies):
                common = [policy.metrics() for policy in policies]
            record = {'run': run, 'event_index': event_index, 'time': t,
                      'event_type': kind, 'user_id': user_id, 'd_1': d[0], 'd_2': d[1]}
            for policy in policies:
                record[policy.name + '_live'] = int(not policy.failed)
                for r in range(2):
                    record[policy.name + f'_utilization_{r+1}'] = policy.used[r] / policy.cap_float[r] if not policy.failed else ''
                flush(policy)
            emit('events', record)
            if time.perf_counter() - last_progress >= 15:
                print(f'run={run} time={t:.3f} events={event_index}', flush=True)
                last_progress = time.perf_counter()
        completed = [policy.finish(args.horizon) for policy in policies]
        for row in completed:
            row.update({'arrival_seed': args.seed + 4 * run, 'demand_seed': args.seed + 4 * run + 1,
                        'duration_seed': args.seed + 4 * run + 2})
        rows.extend(completed)
        common_rows.extend(common if common is not None else [dict(row) for row in completed])
        for policy in policies:
            flush(policy)
            moments.append({'run': run, 'policy': policy.name,
                            'completed_interval_duration': policy.durations.summary(),
                            'completed_interval_utilization': [m.summary() for m in policy.interval_utilization],
                            'censored_final_interval_age': 0. if policy.failed else policy.now - policy.interval_start})
        trace_hashes.append({'run': run, 'events': event_index, 'sha256': digest.hexdigest()})
        print(json.dumps({'run': run, 'seconds_so_far': time.perf_counter() - started,
                          'results': [{'policy': row['policy'], 'attempts': row['full_attempts'],
                                       'failed': row['failed'], 'u1': row['average_utilization_1'],
                                       'u2': row['average_utilization_2']} for row in completed]}), flush=True)
    for handle in files.values():
        handle.close()
    write_csv(args.output / 'runs.csv', rows)
    # Common rows may be snapshots without seed fields. Use a consistent schema.
    for row in common_rows:
        row.update({'arrival_seed': args.seed + 4 * row['run'], 'demand_seed': args.seed + 4 * row['run'] + 1,
                    'duration_seed': args.seed + 4 * row['run'] + 2})
    write_csv(args.output / 'common_horizon_runs.csv', common_rows)
    raw_paths = [args.output / (name + '.csv') for name in ('events', 'attempts', 'intervals')]
    output_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in raw_paths}
    with zipfile.ZipFile(args.output / 'raw_outputs.zip', 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in raw_paths:
            archive.write(path, path.name)
    summary = {'parameters': {'runs': args.runs, 'horizon': args.horizon,
                'arrival_rate': args.arrival_rate, 'departure_rate_per_user': args.departure_rate,
                'initial_k': args.k, 'initial_users': len(demands), 'master_seed': args.seed,
                'departure_relative_drop': .1, 'policies': POLICIES},
               'source_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in [args.engine, args.static_results / 'summary.json',
                              args.static_results / 'demands_and_ratios.csv']},
               'capacity_exact': [str(c) for c in capacities],
               'common_horizon': aggregate(common_rows), 'own_horizon': aggregate(rows),
               'interval_statistics': moments, 'exogenous_trace_sha256': trace_hashes,
               'elapsed_wall_seconds': time.perf_counter() - started,
               'timing_scope': 'Single execution; process CPU time, initialization and CSV I/O excluded. Kernel CPU is contained within policy-event CPU, not additional to it. No hardware speedup claim.',
               'sha256': output_hashes}
    for name in ('runs.csv', 'common_horizon_runs.csv', 'raw_outputs.zip'):
        summary['sha256'][name] = hashlib.sha256((args.output / name).read_bytes()).hexdigest()
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')


if __name__ == '__main__':
    main()
