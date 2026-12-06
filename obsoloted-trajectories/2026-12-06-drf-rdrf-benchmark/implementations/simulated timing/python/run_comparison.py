#!/usr/bin/env python3
"""Matched DPDRF and continuously ready incremental DRF with skipping.

Allocation computation is instantaneous in simulated time. DRF drains feasible
assignments after every external state change; between changes no new assignment
can become feasible. Pending users' external session clocks continue while waiting.
"""
import argparse
import csv
import gzip
import hashlib
import heapq
import importlib.util
import json
import math
import sys
import time
from fractions import Fraction as F
from pathlib import Path


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj


class Service:
    """Lazy integration; touch a user only when its allocation changes."""
    def __init__(self, capacities):
        self.capacities = capacities
        self.records = {}
        self.active = set()
        self.now = self.total_area = self.current_share = 0.

    def advance(self, t):
        self.total_area += (t - self.now) * self.current_share
        self.now = t

    def add(self, i, d, t, initial=False):
        ds = float(max(F(d[r], 1) / self.capacities[r] for r in range(2)))
        self.records[i] = dict(user_id=i, d_1=d[0], d_2=d[1], ds=ds,
                               arrival=t, last=t, tasks=0, integrated_share=0.,
                               integrated_tasks=0., zero_service_duration=0.,
                               first_service=None, initial=int(initial))
        self.active.add(i)

    def change(self, i, count, t):
        r = self.records[i]
        dt = t - r['last']
        r['integrated_tasks'] += dt * r['tasks']
        r['integrated_share'] += dt * r['tasks'] * r['ds']
        r['zero_service_duration'] += dt if r['tasks'] == 0 else 0.
        self.current_share += (count - r['tasks']) * r['ds']
        r['tasks'], r['last'] = count, t
        if count and r['first_service'] is None:
            r['first_service'] = t

    def close(self, i, t, completed):
        r = self.records[i]
        old_count = r['tasks']
        self.change(i, old_count, t)
        self.current_share -= old_count * r['ds']
        self.active.remove(i)
        duration = t - r['arrival']
        r.update(end=t, observed_duration=duration, completed=int(completed),
                 terminal_tasks=old_count, terminal_share=old_count*r['ds'],
                 average_share=r['integrated_share']/duration if duration else None,
                 waiting_to_first=(r['first_service']-r['arrival'])
                    if r['first_service'] is not None else None,
                 never_served=int(r['first_service'] is None))

    def finish(self, t):
        self.advance(t)
        for i in list(self.active):
            self.close(i, t, False)
        summed = sum(r['integrated_share'] for r in self.records.values())
        assert math.isclose(summed, self.total_area, rel_tol=1e-9, abs_tol=1e-8)
        for r in self.records.values():
            assert math.isclose(r['integrated_share'], r['ds']*r['integrated_tasks'],
                                rel_tol=1e-10, abs_tol=1e-10)
        return list(self.records.values())


class Incremental:
    def __init__(self, engine, ratio, capacities, demands):
        self.engine, self.ratio, self.capacities = engine, ratio, capacities
        self.cap_floor = tuple(int(c) for c in capacities)
        self.cap_float = tuple(map(float, capacities))
        self.users = {i:engine.User(d, engine.weight(d, ratio)) for i,d in enumerate(demands)}
        self.heap = [(0,i) for i in self.users]
        heapq.heapify(self.heap)
        self.used = [0,0]
        self.area = [0.,0.]
        self.now = 0.
        self.assignments = self.fit_checks = self.passes = 0
        self.cpu_ns = 0
        self.service = Service(capacities)
        for i,d in enumerate(demands):
            self.service.add(i,d,0.,True)
        self.drain(0.)
        self.initial_assignments = self.assignments
        self.initial_fit_checks = self.fit_checks
        self.assignments = self.fit_checks = self.passes = 0

    def drain(self, t):
        self.passes += 1
        blocked = []
        while self.heap:
            share,i = heapq.heappop(self.heap)
            if i not in self.users:
                continue
            u = self.users[i]
            assert share == u.tasks*u.weight
            self.fit_checks += 1
            if all(self.used[r]+u.d[r] <= self.cap_floor[r] for r in range(2)):
                u.tasks += 1
                self.assignments += 1
                for r in range(2):
                    self.used[r] += u.d[r]
                self.service.change(i,u.tasks,t)
                heapq.heappush(self.heap,(u.tasks*u.weight,i))
            else:
                blocked.append((share,i))
        self.heap = blocked
        heapq.heapify(self.heap)
        assert all(0 <= self.used[r] <= self.cap_floor[r] for r in range(2))

    def advance(self,t):
        for r in range(2):
            self.area[r] += (t-self.now)*self.used[r]/self.cap_float[r]
        self.now = t
        self.service.advance(t)

    def step(self,event):
        t,kind,i,d = event
        self.advance(t)
        started = time.process_time_ns()
        if kind == 'departure':
            u = self.users.pop(i)
            self.service.close(i,t,True)
            for r in range(2):
                self.used[r] -= u.tasks*u.d[r]
        else:
            self.users[i] = self.engine.User(d,self.engine.weight(d,self.ratio))
            self.service.add(i,d,t)
            heapq.heappush(self.heap,(0,i))
        self.drain(t)
        self.cpu_ns += time.process_time_ns()-started


def weighted_quantile(rows,p):
    ordered = sorted((r['average_share'],r['observed_duration']) for r in rows
                     if r['observed_duration']>0)
    total = sum(w for _,w in ordered)
    acc = 0.
    for value,w in ordered:
        acc += w
        if acc >= p*total:
            return value
    return None


def service_metrics(rows):
    valid = [r for r in rows if r['observed_duration']>0]
    completed = [r for r in valid if r['completed']]
    def cohort(sample):
        duration = sum(r['observed_duration'] for r in sample)
        area = sum(r['integrated_share'] for r in sample)
        served = [r for r in sample if not r['never_served']]
        return dict(users=len(sample), residence_time=duration, integrated_share=area,
                    duration_weighted_average_share=area/duration if duration else None,
                    minimum_average_share=min((r['average_share'] for r in sample),default=None),
                    duration_weighted_quantiles={str(p):weighted_quantile(sample,p)
                                                 for p in (.01,.05,.1,.5,.9,.99)},
                    never_served=sum(r['never_served'] for r in sample),
                    zero_service_time_fraction=sum(r['zero_service_duration'] for r in sample)/duration
                        if duration else None,
                    duration_weighted_wait_to_first_among_served=
                        sum(r['waiting_to_first']*r['observed_duration'] for r in served)/
                        sum(r['observed_duration'] for r in served) if served else None)
    return dict(all_observed=cohort(valid), completed_sessions=cohort(completed))


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def main():
    root=Path(__file__).resolve().parents[3]/'experiments'
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--runs',type=int,default=4)
    ap.add_argument('--horizon',type=float,default=100.)
    ap.add_argument('--seed',type=int,default=20261123)
    ap.add_argument('--k',default='1.999')
    ap.add_argument('--arrival-rate',type=float,default=200.)
    ap.add_argument('--departure-rate',type=float,default=1.)
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    matched=module(Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/run_matched.py','incremental_matched')
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','incremental_engine')
    static,ratio,capacities,demands=engine.load_inputs(Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results',F(args.k))
    summaries=[]; all_rows=[]; pairs=[]
    start=time.perf_counter()
    with gzip.open(args.output/'events.csv.gz','wt',newline='') as ef:
        writer=None
        for run in range(args.runs):
            dp=matched.Policy('dpdrf_10pct',run,engine,ratio,capacities,demands)
            observer=Service(capacities)
            for i,d in enumerate(demands):
                observer.add(i,d,0.,True)
                observer.change(i,dp.users[i].tasks,0.)
            inc=Incremental(engine,ratio,capacities,demands)
            digest=hashlib.sha256(); count=0
            for event in matched.event_stream(engine,static,demands,run,args.seed,
                        args.arrival_rate,args.departure_rate,args.horizon):
                t,kind,i,d=event; count+=1
                digest.update(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'.encode())
                observer.advance(t)
                if kind=='departure':
                    observer.close(i,t,True)
                else:
                    observer.add(i,d,t)
                previous=dp.successes
                dp.step(event)
                if not dp.failed:
                    if dp.successes!=previous:
                        for uid,u in dp.users.items():
                            observer.change(uid,u.tasks,t)
                    elif kind=='arrival':
                        observer.change(i,dp.users[i].tasks,t)
                inc.step(event)
                dp.pending.clear()
                row=dict(run=run,event_index=count,time=t,event_type=kind,user_id=i,
                         d_1=d[0],d_2=d[1],dpdrf_failed=int(dp.failed),
                         dpdrf_utilization_1=dp.used[0]/dp.cap_float[0],
                         dpdrf_utilization_2=dp.used[1]/dp.cap_float[1],
                         incremental_utilization_1=inc.used[0]/inc.cap_float[0],
                         incremental_utilization_2=inc.used[1]/inc.cap_float[1],
                         incremental_waiting_users=sum(u.tasks==0 for u in inc.users.values()),
                         dpdrf_full_attempts=dp.attempts)
                if writer is None:
                    writer=csv.DictWriter(ef,fieldnames=list(row)); writer.writeheader()
                writer.writerow(row)
                if dp.failed:
                    break  # common window, no observation beyond DPDRF failure
            horizon=t if dp.failed else args.horizon
            dp.advance(horizon); inc.advance(horizon)
            dr=observer.finish(horizon); ir=inc.service.finish(horizon)
            assert len(dr)==len(ir)
            indexed={r['user_id']:r for r in ir}
            for r in dr:
                other=indexed[r['user_id']]
                assert r['arrival']==other['arrival'] and r['end']==other['end']
                if r['observed_duration']>0:
                    pairs.append(dict(run=run,user_id=r['user_id'],initial=r['initial'],
                        completed=r['completed'],duration=r['observed_duration'],
                        dpdrf_average_share=r['average_share'],
                        incremental_average_share=other['average_share'],
                        difference=r['average_share']-other['average_share']))
            for name,rows in [('dpdrf',dr),('incremental_drf',ir)]:
                for r in rows:
                    r.update(run=run,policy=name)
                all_rows.extend(rows)
            s=dict(run=run,horizon=horizon,events=count,trace_sha256=digest.hexdigest(),
                   dpdrf_failure=int(dp.failed),
                   dpdrf=dict(utilization=[a/horizon for a in dp.area],
                       full_recomputations=dp.successes,buffered_arrivals=dp.buffered,
                       incumbent_starts=dp.incumbent_starts,incumbent_stops=dp.incumbent_stops,
                       policy_cpu_seconds=dp.event_cpu_ns/1e9,**service_metrics(dr)),
                   incremental_drf=dict(utilization=[a/horizon for a in inc.area],
                       scheduling_passes=inc.passes,fit_checks=inc.fit_checks,
                       task_assignments=inc.assignments,incumbent_stops=0,
                       policy_cpu_seconds=inc.cpu_ns/1e9,**service_metrics(ir)))
            summaries.append(s)
            print(json.dumps(dict(run=run,elapsed_seconds=time.perf_counter()-start,
                    failure=s['dpdrf_failure'],dp_u=s['dpdrf']['utilization'],
                    drf_u=s['incremental_drf']['utilization'],
                    minimum_dp=s['dpdrf']['completed_sessions']['minimum_average_share'],
                    minimum_drf=s['incremental_drf']['completed_sessions']['minimum_average_share'])),flush=True)
    write_csv(args.output/'users.csv',all_rows)
    write_csv(args.output/'paired_users.csv',pairs)
    config=dict(vars(args)); config['output']=str(config['output'])
    result=dict(parameters=config,capacity_exact=list(map(str,capacities)),
                ratio_exact=str(ratio),initial_users=len(demands),runs=summaries,
                pooled={name:service_metrics([r for r in all_rows if r['policy']==name])
                        for name in ('dpdrf','incremental_drf')},
                wall_seconds=time.perf_counter()-start,
                validation='capacity assertions, exact-integer share ordering, paired residence windows, and service-integral conservation passed')
    (args.output/'summary.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
