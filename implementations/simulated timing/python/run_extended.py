#!/usr/bin/env python3
"""Authorized matched pilot: floor DPDRF vs nearest-arrival extended variants."""
import argparse
import csv
import gzip
import hashlib
import json
import time
from fractions import Fraction as F
from pathlib import Path
from run_comparison import module, Service, Incremental, service_metrics, write_csv


class Policy:
    def __init__(self,name,engine,ratio,caps,demands,reserve=None,arrival_rule=None):
        self.name,self.engine,self.ratio,self.caps=name,engine,ratio,caps
        self.reserve=reserve
        self.extended=reserve is not None
        self.arrival_rule=arrival_rule or ('nearest' if self.extended else 'floor')
        assert self.arrival_rule in ('floor','nearest','cutoff')
        self.cutoff=None
        self.arrival_extras=self.extra_fit_denials=0
        self.users={i:engine.User(d,engine.weight(d,ratio)) for i,d in enumerate(demands)}
        self.used=[0,0];self.area=[0.,0.];self.now=0.;self.failed=False
        self.attempts=self.arrival_attempts=self.departure_attempts=0
        self.buffered=self.inc_starts=self.inc_stops=0
        self.cpu_ns=self.full_cpu_ns=0
        self.full_rows=[];self.below_reserve=0;self.extra_tasks=0
        self.full(-1,'initial',initial=True)
        self.initial_cpu_ns=self.cpu_ns
        self.cpu_ns=0

    def full(self,new_id,trigger,initial=False):
        began=time.process_time_ns()
        target,k,counts=self.engine.full_pdrf(self.users,self.caps)
        self.full_cpu_ns+=time.process_time_ns()-began
        if counts is None:
            self.failed=True
            self.full_rows.append(dict(time=self.now,trigger=trigger,success=0,k=float(k),extra_tasks=0))
            return
        used=[sum(counts[i]*u.d[r] for i,u in self.users.items()) for r in range(2)]
        extras=0; below=False
        self.cutoff=None
        if self.extended:
            below=any(F(used[r])>self.caps[r]*(1-self.reserve) for r in range(2))
            self.below_reserve+=int(below)
            # Exactly one pass, ascending allocated dominant share, tie by ID.
            for i in sorted(self.users,key=lambda i:(counts[i]*self.users[i].weight,i)):
                u=self.users[i]
                if all(F(used[r]+u.d[r])<=self.caps[r]*(1-self.reserve) for r in range(2)):
                    self.cutoff=counts[i]*u.weight
                    counts[i]+=1;extras+=1
                    for r in range(2):used[r]+=u.d[r]
        if not initial:
            for i,u in self.users.items():
                if i!=new_id:
                    change=counts[i]-u.tasks
                    self.inc_starts+=max(change,0);self.inc_stops+=max(-change,0)
        for i,u in self.users.items():u.tasks=counts[i]
        self.used=used;self.reference=used.copy();self.target=target
        self.extra_tasks+=extras
        self.full_rows.append(dict(time=self.now,trigger=trigger,success=1,k=float(k),
            extra_tasks=extras,base_below_reserve=int(below),
            cutoff_scaled=str(self.cutoff) if self.cutoff is not None else '',
            residual_1=1-used[0]/float(self.caps[0]),residual_2=1-used[1]/float(self.caps[1])))

    def advance(self,t):
        for r in range(2):self.area[r]+=(t-self.now)*self.used[r]/float(self.caps[r])
        self.now=t

    def step(self,event):
        t,kind,i,d=event;self.advance(t);before=self.attempts
        if kind=='departure':
            u=self.users.pop(i)
            for r in range(2):self.used[r]-=u.tasks*u.d[r]
            trigger='departure_drop' if self.users and all(10*self.used[r]<9*self.reference[r]
                for r in range(2) if self.reference[r]>0) else ''
        else:
            u=self.engine.User(d,self.engine.weight(d,self.ratio))
            den=self.target.denominator*u.weight;num=self.target.numerator
            proposal=(2*num+den)//(2*den) if self.arrival_rule=='nearest' else num//den
            self.users[i]=u
            if proposal>=1 and all(self.used[r]+proposal*d[r]<=int(self.caps[r]) for r in range(2)):
                if self.arrival_rule=='cutoff' and self.cutoff is not None and proposal*u.weight<=self.cutoff:
                    if all(self.used[r]+(proposal+1)*d[r]<=int(self.caps[r]) for r in range(2)):
                        proposal+=1;self.arrival_extras+=1
                    else:self.extra_fit_denials+=1
                u.tasks=proposal;self.buffered+=1;trigger=''
                for r in range(2):self.used[r]+=proposal*d[r]
            else:trigger='arrival_fit_or_zero'
        if trigger:
            self.attempts+=1
            self.arrival_attempts+=int(kind=='arrival');self.departure_attempts+=int(kind=='departure')
            self.full(i if kind=='arrival' else -1,trigger)
        assert all(0<=self.used[r]<=int(self.caps[r]) for r in range(2))
        return self.attempts!=before


def main():
    p=Path(__file__).resolve().parent;root=Path(__file__).resolve().parents[3]/'experiments'
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs',type=int,default=4);ap.add_argument('--horizon',type=float,default=100.)
    ap.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[3]/'obsoloted-trajectories/incremental-drf/extended-results')
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','extended_engine')
    matched=module(Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/run_matched.py','extended_matched')
    static,ratio,caps,demands=engine.load_inputs(Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results',F('1.999'))
    allrows=[];summaries=[];fullrows=[];began=time.perf_counter()
    with gzip.open(args.output/'events.csv.gz','wt',newline='') as f:
        writer=None
        for run in range(args.runs):
            policies=[Policy('dpdrf',engine,ratio,caps,demands),
                      Policy('extended_nearest',engine,ratio,caps,demands,F(0)),
                      Policy('extended_nearest_reserve_7p5',engine,ratio,caps,demands,F(3,40))]
            services={}
            for policy in policies:
                obs=Service(caps)
                for i,d in enumerate(demands):
                    obs.add(i,d,0.,True);obs.change(i,policy.users[i].tasks,0.)
                services[policy.name]=obs
            inc=Incremental(engine,ratio,caps,demands)
            digest=hashlib.sha256();events=0
            for event in matched.event_stream(engine,static,demands,run,20261123,200.,1.,args.horizon):
                t,kind,i,d=event;events+=1
                digest.update(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'.encode())
                for policy in policies:
                    obs=services[policy.name];obs.advance(t)
                    if kind=='departure':obs.close(i,t,True)
                    else:obs.add(i,d,t)
                    clock=time.process_time_ns();reset=policy.step(event)
                    policy.cpu_ns+=time.process_time_ns()-clock
                    if not policy.failed:
                        if reset:
                            for uid,u in policy.users.items():obs.change(uid,u.tasks,t)
                        elif kind=='arrival':obs.change(i,policy.users[i].tasks,t)
                inc.step(event)
                row=dict(run=run,event_index=events,time=t,event_type=kind,user_id=i,d_1=d[0],d_2=d[1])
                for policy in policies:
                    row[policy.name+'_failed']=int(policy.failed)
                    row[policy.name+'_full_attempts']=policy.attempts
                    for r in range(2):row[policy.name+f'_utilization_{r+1}']=policy.used[r]/float(caps[r])
                for r in range(2):row[f'incremental_drf_utilization_{r+1}']=inc.used[r]/float(caps[r])
                if writer is None:writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
                if any(x.failed for x in policies):break
            horizon=t if any(x.failed for x in policies) else args.horizon
            result=dict(run=run,horizon=horizon,events=events,trace_sha256=digest.hexdigest(),policies={})
            for policy in policies:
                policy.advance(horizon);records=services[policy.name].finish(horizon)
                for r in records:r.update(run=run,policy=policy.name)
                allrows.extend(records)
                result['policies'][policy.name]=dict(utilization=[a/horizon for a in policy.area],
                    failed=int(policy.failed),full_recomputations=policy.attempts,
                    arrival_recomputations=policy.arrival_attempts,departure_recomputations=policy.departure_attempts,
                    buffered_arrivals=policy.buffered,incumbent_starts=policy.inc_starts,
                    incumbent_stops=policy.inc_stops,extension_extra_tasks_including_initial=policy.extra_tasks,
                    base_distributions_below_reserve=policy.below_reserve,
                    policy_cpu_seconds=policy.cpu_ns/1e9,**service_metrics(records))
                for r in policy.full_rows:r.update(run=run,policy=policy.name)
                fullrows.extend(policy.full_rows)
            inc.advance(horizon);records=inc.service.finish(horizon)
            for r in records:r.update(run=run,policy='incremental_drf')
            allrows.extend(records)
            result['policies']['incremental_drf']=dict(utilization=[a/horizon for a in inc.area],
                failed=0,incumbent_stops=0,**service_metrics(records))
            summaries.append(result)
            print(json.dumps(dict(run=run,elapsed=time.perf_counter()-began,
                results={n:dict(u=v['utilization'],recomputations=v.get('full_recomputations'),
                               minimum=v['completed_sessions']['minimum_average_share'])
                         for n,v in result['policies'].items()})),flush=True)
    write_csv(args.output/'users.csv',allrows)
    # Failure rows have fewer fields; use the union for a stable CSV schema.
    keys=list(dict.fromkeys(k for r in fullrows for k in r))
    with (args.output/'full_allocations.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(fullrows)
    names=list(summaries[0]['policies'])
    pooled={}
    total_time=sum(r['horizon'] for r in summaries)
    for name in names:
        pooled[name]=dict(utilization=[sum(r['policies'][name]['utilization'][j]*r['horizon'] for r in summaries)/total_time for j in range(2)],
            full_recomputations=sum(r['policies'][name].get('full_recomputations',0) for r in summaries),
            incumbent_starts=sum(r['policies'][name].get('incumbent_starts',0) for r in summaries),
            incumbent_stops=sum(r['policies'][name]['incumbent_stops'] for r in summaries),
            **service_metrics([r for r in allrows if r['policy']==name]))
    out=dict(runs=summaries,pooled=pooled,capacity_exact=list(map(str,caps)),
        parameters=dict(arrival_rate=200,departure_hazard=1,seed=20261123,initial_k='1.999',
            initial_users=len(demands),runs=args.runs,requested_horizon=args.horizon,
            arrival_rounding='extended variants: nearest, exact halves up; ordinary DPDRF: floor',
            reserve='7.5% is protected only against extension extras at full allocations; newcomers may consume it. If base PDRF already leaves less, do not reduce base allocations; record the case.',
            full_extension='one pass ascending base allocated dominant share, ID ties, at most one extra task per user',
            simulated_clock='allocation computation and bindings instantaneous'),
        wall_seconds=time.perf_counter()-began,
        timing_scope='DPDRF-variant event times all exclude external service observer. Python single-run diagnostic, not production benchmark. Incremental DRF CPU not compared.')
    (args.output/'summary.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
