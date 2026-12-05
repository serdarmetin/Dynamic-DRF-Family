#!/usr/bin/env python3
"""Matched reserve pilot with configurable reserves and pre-extra cutoff arrivals."""
import csv
import argparse
import gzip
import hashlib
import json
import time
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'implementations/python'))
from run_comparison import module,Service,service_metrics,write_csv
from run_extended import Policy


def main():
    p=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'reserve-search')
    parser.add_argument('--reserves',nargs='+',default=['0.05','0.075','0.10'])
    args=parser.parse_args()
    reserves=[F(value) for value in args.reserves]
    if not reserves or len(set(reserves))!=len(reserves) or any(not 0<b<1 for b in reserves):
        parser.error('Supply distinct reserve fractions strictly between zero and one.')
    settings=[('cutoff_reserve_'+format(float(b*100),'g').replace('.','p'),b) for b in reserves]
    out=args.output
    if (out/'summary.json').exists():
        parser.error('Choose a fresh output directory to preserve recorded results.')
    out.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parents[3]/'experiments'
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','reserve_engine')
    matched=module(Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/run_matched.py','reserve_matched')
    static,ratio,caps,demands=engine.load_inputs(Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results',F('1.999'))
    results=[];allrows=[];fullrows=[];started=time.perf_counter()
    with gzip.open(out/'events.csv.gz','wt',newline='') as f:
        writer=None
        for run in range(4):
            policies=[Policy('dpdrf',engine,ratio,caps,demands)]+[
                Policy(name,engine,ratio,caps,demands,b,arrival_rule='cutoff') for name,b in
                settings]
            observers={}
            for policy in policies:
                observer=Service(caps)
                for i,d in enumerate(demands):
                    observer.add(i,d,0.,True);observer.change(i,policy.users[i].tasks,0.)
                observers[policy.name]=observer
            digest=hashlib.sha256();events=0
            for event in matched.event_stream(engine,static,demands,run,20261123,200.,1.,100.):
                t,kind,i,d=event;events+=1
                digest.update(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'.encode())
                # Rotate measurement order; observers and CSV are outside CPU timing.
                shift=events%len(policies)
                for policy in policies[shift:]+policies[:shift]:
                    observer=observers[policy.name];observer.advance(t)
                    if kind=='departure':observer.close(i,t,True)
                    else:observer.add(i,d,t)
                    clock=time.process_time_ns();reset=policy.step(event)
                    policy.cpu_ns+=time.process_time_ns()-clock
                    if not policy.failed:
                        if reset:
                            for uid,u in policy.users.items():observer.change(uid,u.tasks,t)
                        elif kind=='arrival':observer.change(i,policy.users[i].tasks,t)
                row=dict(run=run,event_index=events,time=t,event_type=kind,user_id=i,d_1=d[0],d_2=d[1])
                for policy in policies:
                    row[policy.name+'_failed']=int(policy.failed)
                    row[policy.name+'_recomputations']=policy.attempts
                    for r in range(2):row[policy.name+f'_utilization_{r+1}']=policy.used[r]/float(caps[r])
                if writer is None:writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
                if any(policy.failed for policy in policies):break
            end=t if any(policy.failed for policy in policies) else 100.
            run_result=dict(run=run,events=events,horizon=end,trace_sha256=digest.hexdigest(),policies={})
            for policy in policies:
                policy.advance(end);records=observers[policy.name].finish(end)
                for r in records:r.update(run=run,policy=policy.name)
                allrows.extend(records)
                run_result['policies'][policy.name]=dict(
                    integrated_utilization=policy.area.copy(),
                    utilization=[a/end for a in policy.area],
                    failed=int(policy.failed),full_recomputations=policy.attempts,
                    arrival_recomputations=policy.arrival_attempts,departure_recomputations=policy.departure_attempts,
                    buffered_arrivals=policy.buffered,arrival_extra_tasks=policy.arrival_extras,
                    extra_denied_but_base_admitted=policy.extra_fit_denials,
                    base_distributions_below_reserve=policy.below_reserve,
                    incumbent_starts=policy.inc_starts,incumbent_stops=policy.inc_stops,
                    policy_cpu_seconds=policy.cpu_ns/1e9,**service_metrics(records))
                for r in policy.full_rows:r.update(run=run,policy=policy.name)
                fullrows.extend(policy.full_rows)
            results.append(run_result)
            print(json.dumps(dict(run=run,elapsed=time.perf_counter()-started,
                policies={n:dict(integrated=v['integrated_utilization'],recomputations=v['full_recomputations'],
                    cpu=v['policy_cpu_seconds'],minimum=v['completed_sessions']['minimum_average_share'])
                    for n,v in run_result['policies'].items()})),flush=True)
    names=list(results[0]['policies']);total=sum(r['horizon'] for r in results)
    pooled={}
    for name in names:
        area=[sum(r['policies'][name]['integrated_utilization'][j] for r in results) for j in range(2)]
        pooled[name]=dict(integrated_utilization=area,utilization=[a/total for a in area],
            **{key:sum(r['policies'][name][key] for r in results) for key in
               ('full_recomputations','arrival_recomputations','departure_recomputations',
                'incumbent_starts','incumbent_stops','policy_cpu_seconds',
                'arrival_extra_tasks','extra_denied_but_base_admitted','base_distributions_below_reserve')},
            **service_metrics([r for r in allrows if r['policy']==name]))
    write_csv(out/'users.csv',allrows)
    keys=list(dict.fromkeys(k for r in fullrows for k in r))
    with (out/'full_allocations.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(fullrows)
    summary=dict(runs=results,pooled=pooled,observed_time=total,
        capacity_exact=list(map(str,caps)),wall_seconds=time.perf_counter()-started,
        parameters=dict(arrival_rate=200,departure_hazard=1,seed=20261123,initial_k='1.999',
            initial_users=200,runs=4,horizon=100,reserves=args.reserves,
            arrival_rule='floor h/ds; recompute if base zero or infeasible; if base share <= saved pre-extra cutoff, add one if it fits, otherwise retain feasible base',
            cutoff='pre-extra dominant share of last user granted an extension task; disabled if no extras granted',
            reserve='minimum residual protected from full-allocation extension extras, consumable by subsequent arrivals; base PDRF not reduced if residual below reserve',
            extension='one ascending base-total-dominant-share pass; at most one extra task each; ID ties',
            departure_trigger='all positive-reference resources fall below 90% of actual post-extension usage',
            clocks='all policy computation and binding instantaneous in simulated clock'),
        timing_scope='Same event-transition CPU boundary and exact base kernel across all compared policies, observers and file writes excluded. Single Python executions, not production performance estimates.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
