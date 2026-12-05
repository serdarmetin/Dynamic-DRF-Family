#!/usr/bin/env python3
"""Independent Fraction-based scan oracle and saved-result consistency checks."""
import csv
import json
import math
import random
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'implementations/python'))
from run_comparison import module, Incremental


def main():
    here=Path(__file__).resolve().parent
    engine=module(Path(__file__).resolve().parents[2]/'experiments/pilots/failure-time-extension/run_dynamic.py','oracle_engine')
    rng=random.Random(49812); caps=(F(50),F(75)); demands=[(2,9),(7,2),(5,6)]
    policy=Incremental(engine,F(2,3),caps,demands)
    users={i:[d,0] for i,d in enumerate(demands)}
    area={i:0. for i in users}
    def drain():
        used=[sum(d[r]*g for d,g in users.values()) for r in range(2)]
        while True:
            fit=[i for i,(d,g) in users.items()
                 if all(used[r]+d[r]<=caps[r] for r in range(2))]
            if not fit:
                return
            i=min(fit,key=lambda i:(users[i][1]*max(
                F(users[i][0][r],1)/caps[r] for r in range(2)),i))
            d,g=users[i]; users[i][1]+=1
            for r in range(2):
                used[r]+=d[r]
    def check():
        assert {i:u.tasks for i,u in policy.users.items()}=={i:g for i,(d,g) in users.items()}
    drain(); check(); t=0.; next_id=3
    for step in range(2000):
        dt=rng.expovariate(3); t+=dt
        for i,(d,g) in users.items():
            area[i]+=dt*g*float(max(F(d[r],1)/caps[r] for r in range(2)))
        if users and (rng.random()<.5 or len(users)>15):
            i=rng.choice(list(users)); d,g=users.pop(i); event=(t,'departure',i,d)
        else:
            i=next_id; next_id+=1; d=(rng.randint(0,9),rng.randint(1,12))
            users[i]=[d,0]; area[i]=0.; event=(t,'arrival',i,d)
        policy.step(event); drain(); check()
    records=policy.service.finish(t)
    for r in records:
        assert math.isclose(r['integrated_share'],area[r['user_id']],rel_tol=1e-10,abs_tol=1e-9)
    result=dict(independent_oracle_events=2000,independent_integrals=len(records),
                oracle_status='passed')
    summary=json.loads((here/'results/summary.json').read_text())
    historical=json.loads((Path(__file__).resolve().parents[2]/'experiments/pilots/matched-pdrf/results/summary.json').read_text())
    old=list(csv.DictReader((Path(__file__).resolve().parents[2]/'experiments/pilots/matched-pdrf/results/runs.csv').open()))
    for r in summary['runs']:
        trace=next(x for x in historical['exogenous_trace_sha256'] if x['run']==r['run'])
        assert trace['sha256']==r['trace_sha256'] and trace['events']==r['events']
        prev=next(x for x in old if int(x['run'])==r['run'] and x['policy']=='dpdrf_10pct')
        for j in range(2):
            assert math.isclose(float(prev[f'average_utilization_{j+1}']),
                                r['dpdrf']['utilization'][j],rel_tol=1e-12)
        assert int(prev['successful_recomputations'])==r['dpdrf']['full_recomputations']
    # Completed-session sensitivity, excluding simultaneous initial arrivals.
    rows=list(csv.DictReader((here/'results/users.csv').open()))
    sensitivity=[]
    for minimum_duration in (0.,.1,.5,1.):
        for name in ('dpdrf','incremental_drf'):
            sample=[r for r in rows if r['policy']==name and int(r['completed'])
                    and not int(r['initial']) and float(r['observed_duration'])>=minimum_duration]
            sensitivity.append(dict(minimum_duration=minimum_duration,policy=name,users=len(sample),
                minimum_average_share=min(float(r['average_share']) for r in sample),
                never_served=sum(int(r['never_served']) for r in sample)))
    result.update(historical_dpdrf_runs_matched=len(summary['runs']),
                  historical_event_hashes_matched=len(summary['runs']),
                  integral_conservation='asserted in pilot for both policies in every run',
                  duration_sensitivity=sensitivity,
                  timing_scope='Diagnostic only: incremental timing includes service tracking; DPDRF timing excludes external service tracking. Do not compare these CPU values.')
    (here/'results/validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
