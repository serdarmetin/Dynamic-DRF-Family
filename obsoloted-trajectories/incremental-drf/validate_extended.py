#!/usr/bin/env python3
"""Independent Fraction oracle for the one-pass extension and dynamic rules."""
import csv
import json
import math
import random
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'implementations/python'))
from run_comparison import module
from run_extended import Policy


def oracle_full(users,caps,reserve):
    ds={i:max(F(u[0][r],1)/caps[r] for r in range(2)) for i,u in users.items()}
    h=min(caps[r]/sum(F(u[0][r],1)/ds[i] for i,u in users.items()) for r in range(2))
    assert h>=max(ds.values())
    counts={i:int(h/ds[i]) for i in users}
    used=[sum(counts[i]*u[0][r] for i,u in users.items()) for r in range(2)]
    if reserve is not None:
        for i in sorted(users,key=lambda i:(counts[i]*ds[i],i)):
            d=users[i][0]
            if all(used[r]+d[r]<=caps[r]*(1-reserve) for r in range(2)):
                counts[i]+=1
                for r in range(2):used[r]+=d[r]
    for i,g in counts.items():users[i][1]=g
    return h,used


def main():
    p=Path(__file__).resolve().parent
    engine=module(Path(__file__).resolve().parents[2]/'experiments/pilots/failure-time-extension/run_dynamic.py','ext_validation_engine')
    rng=random.Random(7819);caps=(F(500),F(750));ratio=F(2,3)
    for trial in range(200):
        demands=[(rng.randrange(1,26),rng.randrange(1,26)) for _ in range(rng.randrange(2,16))]
        for reserve in (F(0),F(3,40)):
            oracle={i:[d,0] for i,d in enumerate(demands)}
            _,used=oracle_full(oracle,caps,reserve)
            policy=Policy('oracle_test',engine,ratio,caps,demands,reserve)
            assert policy.used==used
            assert {i:u.tasks for i,u in policy.users.items()}=={i:u[1] for i,u in oracle.items()}
    for num,den,expected in ((1,2,1),(3,2,2),(49,100,0),(51,100,1),(149,100,1),(151,100,2)):
        assert (2*num+den)//(2*den)==expected
    dynamic_checks=0
    for reserve in (None,F(0),F(3,40)):
        rng=random.Random(49182)
        demands=[(rng.randrange(1,26),rng.randrange(1,26)) for _ in range(8)]
        oracle={i:[d,0] for i,d in enumerate(demands)}
        h,used=oracle_full(oracle,caps,reserve);reference=used.copy()
        policy=Policy('dynamic_oracle',engine,ratio,caps,demands,reserve)
        t=0.;next_id=8;attempts=0
        for step in range(1000):
            t+=rng.expovariate(3)
            if len(oracle)>1 and (rng.random()<.5 or len(oracle)>15):
                i=rng.choice(list(oracle));d,g=oracle.pop(i)
                for r in range(2):used[r]-=g*d[r]
                event=(t,'departure',i,d)
                reset=all(10*used[r]<9*reference[r] for r in range(2) if reference[r]>0)
            else:
                i=next_id;next_id+=1;d=(rng.randrange(1,26),rng.randrange(1,26))
                ds=max(F(d[r],1)/caps[r] for r in range(2));x=h/ds
                g=int(x+F(1,2)) if reserve is not None else int(x)
                oracle[i]=[d,0]
                reset=g==0 or not all(used[r]+g*d[r]<=caps[r] for r in range(2))
                if not reset:
                    oracle[i][1]=g
                    for r in range(2):used[r]+=g*d[r]
                event=(t,'arrival',i,d)
            if reset:
                h,used=oracle_full(oracle,caps,reserve);reference=used.copy();attempts+=1
            policy.step(event)
            assert not policy.failed
            assert policy.used==used and policy.reference==reference and policy.attempts==attempts
            assert {i:u.tasks for i,u in policy.users.items()}=={i:u[1] for i,u in oracle.items()}
            dynamic_checks+=1
    result=dict(independent_full_oracle_cases=400,rounding_boundary_cases=6,
                independent_dynamic_event_checks=dynamic_checks,status='passed')
    saved=json.loads((p/'results/summary.json').read_text())
    new=json.loads((p/'extended-results/summary.json').read_text())
    for row in new['runs']:
        previous=next(r for r in saved['runs'] if r['run']==row['run'])
        assert row['trace_sha256']==previous['trace_sha256'] and row['events']==previous['events']
        for name in ('dpdrf','incremental_drf'):
            for r in range(2):
                assert math.isclose(row['policies'][name]['utilization'][r],previous[name]['utilization'][r],rel_tol=1e-12)
            for key in ('minimum_average_share','integrated_share'):
                assert math.isclose(row['policies'][name]['completed_sessions'][key],previous[name]['completed_sessions'][key],rel_tol=1e-10,abs_tol=1e-10)
        assert row['policies']['dpdrf']['full_recomputations']==previous['dpdrf']['full_recomputations']
    # Verify matched observation windows across all four policies.
    residence={};count=0
    with (p/'extended-results/users.csv').open() as f:
        for row in csv.DictReader(f):
            key=(row['run'],row['user_id']);window=(row['arrival'],row['end'],row['completed'])
            if key in residence:assert residence[key]==window
            else:residence[key]=window
            count+=1
    assert count==4*len(residence)
    result.update(historical_control_runs_matched=len(new['runs']),matched_users=len(residence),
                  service_integral_conservation='checked during execution for every policy and run')
    (p/'extended-results/validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
