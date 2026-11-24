#!/usr/bin/env python3
"""One-resource integer DPDRF versus continuous Algorithm A (Im et al., Sec. 4).

Equal weights give unweighted one-resource fairness. Continuous allocations are
not rounded, constrained to one task, or modified to improve utilization.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import platform
import random
import statistics
import sys
import time
import zipfile
from fractions import Fraction as F
from pathlib import Path


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class Moments:
    def __init__(self):
        self.n = 0
        self.mean = self.m2 = 0.

    def add(self, value):
        self.n += 1
        delta = value - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (value - self.mean)

    def summary(self):
        return {'n': self.n, 'mean': self.mean if self.n else None,
                'population_sd': math.sqrt(max(0., self.m2 / self.n)) if self.n else None}


class Base:
    def __init__(self, capacity, run, phase):
        self.capacity = capacity
        self.cap = float(capacity)
        self.run, self.phase = run, phase
        self.now = self.area = self.interval_start = self.interval_area = 0.
        self.used = 0
        self.failed = False
        self.failure_trigger = ''
        self.events = self.arrivals = self.departures = self.full_attempts = 0
        self.successes = self.arrival_resets = self.departure_resets = 0
        self.incumbent_changes = 0
        self.pending = []
        self.reset_this_event = False
        self.event_ns = Moments()
        self.reset_event_ns = Moments()
        self.ordinary_event_ns = Moments()
        self.cpu_ns = 0
        self.interval_durations = Moments()
        self.interval_utilizations = Moments()
        self.interval_count = 0
        self.closed_duration = self.closed_area = 0.
        self.minimum_fractional_task = math.inf
        self.minimum_fair_ratio = math.inf

    def advance(self, t):
        if self.failed:
            return
        increment = (t - self.now) * self.used / self.cap
        assert t >= self.now
        self.area += increment
        self.interval_area += increment
        self.now = t

    def close_interval(self, ending, completed):
        duration = self.now - self.interval_start
        if duration == 0 and not completed:
            return
        assert duration > 0
        row = {'run': self.run, 'policy': self.name, 'phase': self.phase,
               'interval': self.interval_count, 'start': self.interval_start,
               'end': self.now, 'duration': duration, 'ending': ending,
               'completed': int(completed), 'integrated_utilization': self.interval_area,
               'average_utilization': self.interval_area / duration}
        self.closed_duration += duration
        self.closed_area += self.interval_area
        if completed:
            self.interval_durations.add(duration)
            self.interval_utilizations.add(row['average_utilization'])
        self.interval_count += 1
        self.pending.append(('intervals', row))

    def record_reset(self, kind, success, before, changes, k=None):
        self.pending.append(('resets', {
            'run': self.run, 'policy': self.name, 'phase': self.phase,
            'event_index': self.events, 'time': self.now, 'event_type': kind,
            'success': int(success), 'active_users': len(self.users),
            'k': float(k) if k is not None else '',
            'utilization_before': before / self.cap,
            'utilization_after': self.used / self.cap,
            'incumbent_changes': changes}))

    def audit(self):
        raise NotImplementedError

    def metrics(self):
        return {'run': self.run, 'policy': self.name, 'phase': self.phase,
                'observed_duration': self.now, 'failed': int(self.failed),
                'failure_trigger': self.failure_trigger,
                'events': self.events, 'arrivals': self.arrivals, 'departures': self.departures,
                'full_attempts': self.full_attempts, 'successful_resets': self.successes,
                'arrival_resets': self.arrival_resets, 'departure_resets': self.departure_resets,
                'incumbent_allocation_changes': self.incumbent_changes,
                'cpu_seconds': self.cpu_ns / 1e9,
                'cpu_microseconds_per_event': self.cpu_ns / (1000 * self.events) if self.events else None,
                'integrated_utilization': self.area,
                'average_utilization': self.area / self.now if self.now else None,
                'initial_utilization': self.initial_utilization,
                'initialization_seconds': self.initialization_seconds,
                'initialization_resets': self.initialization_resets,
                'minimum_audited_fractional_tasks': self.minimum_fractional_task,
                'minimum_audited_ratio_to_equal_share': self.minimum_fair_ratio}

    def finish(self, horizon):
        if not self.failed:
            self.advance(horizon)
            self.close_interval('censored', False)
        assert math.isclose(self.closed_duration, self.now, abs_tol=1e-9)
        assert math.isclose(self.closed_area, self.area, rel_tol=1e-10, abs_tol=1e-8)
        self.audit()
        return self.metrics()


class DPDRF(Base):
    name = 'dpdrf_integer'

    def __init__(self, capacity, demands, run=0):
        super().__init__(capacity, run, -1)
        self.cap_floor = int(capacity)
        started = time.perf_counter()
        self.users = {i: (d, 0) for i, d in enumerate(demands)}
        self.target, k, counts, self.used = self.full()
        assert k >= 1
        self.users = {i: (d, counts[i]) for i, (d, _) in self.users.items()}
        self.reference = self.used
        self.initialization_seconds = time.perf_counter() - started
        self.initialization_resets = 1
        self.initial_utilization = self.used / self.cap
        self.audit()

    def full(self):
        n = len(self.users)
        target = self.capacity / n
        k = target / max(d for d, _ in self.users.values())
        if k < 1:
            return target, k, None, None
        num, den = self.capacity.numerator, self.capacity.denominator * n
        counts = {i: num // (den * d) for i, (d, _) in self.users.items()}
        return target, k, counts, sum(counts[i] * d for i, (d, _) in self.users.items())

    def handle(self, event):
        self.reset_this_event = False
        t, kind, user_id, d = event
        self.events += 1
        trigger = False
        if kind == 'arrival':
            self.arrivals += 1
            g = self.target.numerator // (self.target.denominator * d)
            if g >= 1 and self.used + g * d <= self.cap_floor:
                self.users[user_id] = (d, g)
                self.used += g * d
            else:
                self.users[user_id] = (d, 0)
                trigger = True
        else:
            self.departures += 1
            old_d, g = self.users.pop(user_id)
            self.used -= old_d * g
            trigger = bool(self.users) and 10 * self.used < 9 * self.reference
        if trigger:
            self.reset_this_event = True
            self.full_attempts += 1
            self.close_interval(kind, True)
            before = self.used
            target, k, counts, used = self.full()
            changes = 0
            if counts is None:
                self.failed = True
                self.failure_trigger = kind
                if kind == 'arrival':
                    self.users.pop(user_id)
            else:
                changes = sum(counts[i] != g for i, (_, g) in self.users.items()
                              if kind == 'departure' or i != user_id)
                self.incumbent_changes += changes
                self.users = {i: (old_d, counts[i]) for i, (old_d, _) in self.users.items()}
                self.target, self.used, self.reference = target, used, used
                self.successes += 1
                self.arrival_resets += kind == 'arrival'
                self.departure_resets += kind == 'departure'
                self.interval_start, self.interval_area = self.now, 0.
            self.record_reset(kind, counts is not None, before, changes, k)
        assert 0 <= self.used <= self.cap_floor

    def audit(self):
        assert self.used == sum(d * g for d, g in self.users.values())
        for d, g in self.users.values():
            assert g >= 1 and g == self.target // d
            assert self.target - d < g * d <= self.target
            self.minimum_fractional_task = min(self.minimum_fractional_task, g)
        if self.users:
            self.minimum_fair_ratio = min(self.minimum_fair_ratio,
                min(d * g for d, g in self.users.values()) * len(self.users) / self.cap)


class Published(Base):
    name = 'published_continuous'

    def __init__(self, capacity, demands, theta, run=0, phase=0):
        super().__init__(capacity, run, phase)
        self.theta = float(theta)
        assert .5 <= self.theta < 1
        self.users = {}
        self.lower = self.upper = None
        started = time.perf_counter()
        startup_resets = 0
        # Initialize by the published arrival rule, not an extra reset at n=200.
        for i, d in enumerate(demands):
            crossed, _ = self.update('arrival', i, d)
            startup_resets += crossed
        self.initialization_seconds = time.perf_counter() - started
        self.initialization_resets = startup_resets
        self.initial_utilization = self.used / self.cap
        self.audit()

    def set_band(self, n):
        lower = self.theta
        while n < lower:
            lower /= 2
        while n >= 2 * lower:
            lower *= 2
        self.lower, self.upper = lower, 2 * lower

    def update(self, kind, user_id, d):
        n_before = len(self.users)
        if kind == 'arrival':
            n = n_before + 1
            share = self.cap / (2 * n)
            self.users[user_id] = (d, share)
            self.used += share
        else:
            _, share = self.users.pop(user_id)
            self.used -= share
            n = n_before - 1
        self.before_reset = self.used
        if n == 0:
            self.used = 0.
            self.lower = self.upper = None
            return False, 0
        if n_before == 0:
            self.set_band(n)
            return False, 0
        crossed = n < self.lower or n >= self.upper
        changes = 0
        if crossed:
            share = self.cap / (2 * n)
            changes = sum(old != share for i, (_, old) in self.users.items()
                          if kind == 'departure' or i != user_id)
            self.users = {i: (old_d, share) for i, (old_d, _) in self.users.items()}
            self.used = n * share
            self.set_band(n)
        assert -1e-9 * self.cap <= self.used <= (1 + 1e-9) * self.cap
        return crossed, changes

    def handle(self, event):
        t, kind, user_id, d = event
        self.events += 1
        self.arrivals += kind == 'arrival'
        self.departures += kind == 'departure'
        crossed, changes = self.update(kind, user_id, d)
        self.reset_this_event = crossed
        if crossed:
            self.full_attempts += 1
            self.successes += 1
            self.incumbent_changes += changes
            self.arrival_resets += kind == 'arrival'
            self.departure_resets += kind == 'departure'
            self.close_interval(kind, True)
            self.interval_start, self.interval_area = self.now, 0.
            self.record_reset(kind, True, self.before_reset, changes)

    def audit(self):
        total = math.fsum(x for _, x in self.users.values())
        assert math.isclose(total, self.used, rel_tol=1e-10, abs_tol=1e-8)
        if self.users:
            n = len(self.users)
            assert self.lower <= n < self.upper
            minimum = min(x for _, x in self.users.values())
            assert minimum * n / self.cap >= .25 - 1e-12
            self.minimum_fair_ratio = min(self.minimum_fair_ratio, minimum * n / self.cap)
            self.minimum_fractional_task = min(self.minimum_fractional_task,
                min(x / d for d, x in self.users.values()))
        assert -1e-9 <= self.used / self.cap <= 1 + 1e-9


def execute(policy, event):
    if policy.failed:
        return
    policy.advance(event[0])  # time integration excluded from policy CPU timing
    started = time.process_time_ns()
    policy.handle(event)
    elapsed = time.process_time_ns() - started
    policy.cpu_ns += elapsed
    policy.event_ns.add(elapsed)
    (policy.reset_event_ns if policy.reset_this_event else policy.ordinary_event_ns).add(elapsed)


def write_csv(path, rows):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def aggregate(rows):
    output = {}
    for name in ('dpdrf_integer', 'published_continuous'):
        sample = [r for r in rows if r['policy'] == name]
        duration = sum(r['observed_duration'] for r in sample)
        events = sum(r['events'] for r in sample)
        output[name] = {'executions': len(sample), 'total_duration': duration,
            'mean_utilization': sum(r['integrated_utilization'] for r in sample) / duration,
            'mean_full_attempts_per_trajectory': statistics.mean(r['full_attempts'] for r in sample),
            'full_attempts_per_time': sum(r['full_attempts'] for r in sample) / duration,
            'full_attempts_per_1000_events': 1000 * sum(r['full_attempts'] for r in sample) / events,
            'mean_incumbent_changes_per_trajectory': statistics.mean(r['incumbent_allocation_changes'] for r in sample),
            'incumbent_changes_per_event': sum(r['incumbent_allocation_changes'] for r in sample) / events,
            'mean_cpu_microseconds_per_event': sum(r['cpu_seconds'] for r in sample) * 1e6 / events,
            'total_cpu_seconds': sum(r['cpu_seconds'] for r in sample),
            'failures': sum(r['failed'] for r in sample),
            'per_execution_utilization_min': min(r['average_utilization'] for r in sample),
            'per_execution_utilization_max': max(r['average_utilization'] for r in sample)}
    return output


def main():
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--runs', type=int, default=4)
    parser.add_argument('--phases', type=int, default=8)
    parser.add_argument('--horizon', type=float, default=100.)
    args = parser.parse_args()
    assert args.runs > 0 and args.phases > 0 and args.horizon > 0
    args.output.mkdir(parents=True, exist_ok=True)
    matched_path = root / 'matched-pdrf-pilot/run_matched.py'
    engine_path = root / 'failure-time-extension/run_dynamic.py'
    matched = load_module(matched_path, 'matched_helpers')
    engine = matched.load_engine(engine_path)
    static_path = root / 'capacity-buffer-pilot/results'
    static, _, _, pairs = engine.load_inputs(static_path, F('1.999'))
    demands = [max(d) for d in pairs]
    capacity = F('1.999') * len(demands) * max(demands)
    write_csv(args.output / 'initial_demands.csv', [{'user_id': i, 'd_1_original': pair[0],
              'd_2_original': pair[1], 'scalar_demand': demands[i]} for i, pair in enumerate(pairs)])
    files, writers = {}, {}
    def emit(name, row):
        if name not in files:
            files[name] = (args.output / (name + '.csv')).open('w', newline='')
            writers[name] = csv.DictWriter(files[name], fieldnames=list(row))
            writers[name].writeheader()
        writers[name].writerow(row)
    def flush(policy):
        for name, row in policy.pending:
            emit(name, row)
        policy.pending.clear()
    own, common, phases, details, traces = [], [], [], [], []
    start = time.perf_counter()
    for run in range(args.runs):
        policies = [DPDRF(capacity, demands, run)]
        for phase in range(args.phases):
            seed = 2026112400 + 100 * run + phase
            theta = .5 + random.Random(seed).random() / 2
            policies.append(Published(capacity, demands, theta, run, phase))
            phases.append({'run': run, 'phase': phase, 'seed': seed,
                           'theta': theta, 'theta_exact_float': str(F(theta)),
                           'initial_lower_threshold': policies[-1].lower,
                           'initial_upper_threshold': policies[-1].upper,
                           'initial_utilization': policies[-1].initial_utilization})
        snapshot = None
        trace_hash = hashlib.sha256()
        event_index = 0
        for event_index, event in enumerate(matched.event_stream(engine, static, pairs, run,
                    20261123, 200., 1., args.horizon), 1):
            t, kind, user_id, pair = event
            d = max(pair)
            scalar_event = (t, kind, user_id, d)
            trace_hash.update(f'{t.hex()}|{kind}|{user_id}|{d}\n'.encode())
            offset = event_index % len(policies)
            for policy in policies[offset:] + policies[:offset]:
                execute(policy, scalar_event)
            if snapshot is None and policies[0].failed:
                snapshot = [policy.metrics() for policy in policies]
            if event_index % 1024 == 0:
                for policy in policies:
                    policy.audit()  # diagnostic scans excluded from CPU measurements
            values = [p.used / p.cap for p in policies[1:]]
            emit('events', {'run': run, 'event_index': event_index, 'time': t,
                 'event_type': kind, 'user_id': user_id, 'scalar_demand': d,
                 'dpdrf_live': int(not policies[0].failed),
                 'dpdrf_utilization': policies[0].used / policies[0].cap if not policies[0].failed else '',
                 'published_phase_mean_utilization': statistics.mean(values),
                 'published_phase_min_utilization': min(values),
                 'published_phase_max_utilization': max(values),
                 'published_reset_phase_mask': sum(1 << p.phase for p in policies[1:] if p.reset_this_event)})
            if run == 0 and event_index <= 5000:
                emit('event_detail', {'event_index': event_index, 'time': t,
                     'dpdrf': policies[0].used / policies[0].cap,
                     **{f'published_phase_{p.phase}': p.used / p.cap for p in policies[1:]}})
            for policy in policies:
                flush(policy)
        completed = [policy.finish(args.horizon) for policy in policies]
        own.extend(completed)
        common.extend(snapshot if snapshot is not None else [dict(row) for row in completed])
        for policy in policies:
            flush(policy)
            details.append({'run': run, 'policy': policy.name, 'phase': policy.phase,
                'event_cpu_nanoseconds': policy.event_ns.summary(),
                'reset_event_cpu_nanoseconds': policy.reset_event_ns.summary(),
                'ordinary_event_cpu_nanoseconds': policy.ordinary_event_ns.summary(),
                'completed_interval_duration': policy.interval_durations.summary(),
                'completed_interval_utilization': policy.interval_utilizations.summary(),
                'censored_interval_age': 0. if policy.failed else policy.now - policy.interval_start})
        traces.append({'run': run, 'events': event_index, 'scalar_trace_sha256': trace_hash.hexdigest()})
        print(json.dumps({'run': run, 'elapsed_seconds': time.perf_counter() - start,
              'dpdrf': {'utilization': completed[0]['average_utilization'], 'resets': completed[0]['full_attempts']},
              'published': {'mean_utilization': statistics.mean(r['average_utilization'] for r in completed[1:]),
                            'mean_resets': statistics.mean(r['full_attempts'] for r in completed[1:])}}), flush=True)
    for handle in files.values():
        handle.close()
    write_csv(args.output / 'runs.csv', own)
    write_csv(args.output / 'common_horizon_runs.csv', common)
    write_csv(args.output / 'phases.csv', phases)
    raw_names = ['events.csv', 'event_detail.csv', 'resets.csv', 'intervals.csv']
    with zipfile.ZipFile(args.output / 'raw_outputs.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in raw_names:
            archive.write(args.output / name, name)
    source_paths = [matched_path, engine_path, static_path / 'demands_and_ratios.csv', static_path / 'summary.json']
    summary = {'parameters': {'event_streams': args.runs, 'phases_per_stream': args.phases,
                  'horizon': args.horizon, 'arrival_rate': 200., 'departure_rate_per_user': 1.,
                  'initial_users': len(demands), 'initial_k': '1.999', 'capacity_exact': str(capacity),
                  'demand_projection': 'maximum of original two reference demands, both initially and at arrivals',
                  'all_published_weights': 1, 'phase_seed_base': 2026112400,
                  'allocation_precision': 'integer tasks and exact rational target for DPDRF; unrounded double resource quantities for published continuous allocations',
                  'published_initialization': 'sequential insertion of initial users by Algorithm A at time zero; no extra reset'},
               'common_horizon': aggregate(common), 'own_horizon': aggregate(own),
               'per_execution_details': details, 'traces': traces,
               'initial_scalar_demands': {'mean': statistics.mean(demands), 'population_sd': statistics.pstdev(demands),
                   'cv': statistics.pstdev(demands) / statistics.mean(demands), 'maximum': max(demands)},
               'source_sha256': {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths},
               'implementation': {'python': platform.python_version(), 'system': platform.system() + ' ' + platform.machine(),
                   'timing': 'Single execution; process CPU per event; initialization, integration, periodic audits, CSV output and driver aggregation excluded; rotating execution order. Policies use their natural numerical representations.'},
               'elapsed_wall_seconds': time.perf_counter() - start,
               'sha256': {name: hashlib.sha256((args.output / name).read_bytes()).hexdigest()
                   for name in raw_names + ['raw_outputs.zip', 'initial_demands.csv', 'runs.csv', 'common_horizon_runs.csv', 'phases.csv']}}
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')


if __name__ == '__main__':
    main()
