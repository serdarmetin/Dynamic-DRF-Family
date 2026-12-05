#!/usr/bin/env python3
import csv
import json
import math
import random
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'implementations/python'))
from run_comparison import module
from run_extended import Policy


def full(users,caps,b):
    ds={i:max(F(u[0][r],1)/caps[r] for r in range(2)) for i,u in users.items()}
    h=min(caps[r]/sum(F(u[0][r],1)/ds[i] for i,u in users.items()) for r in range(2))
    assert h>=max(ds.values())
    g={i:int(h/ds[i]) for i in users};cutoff=None
    used=[sum(g[i]*u[0][r] for i,u in users.items()) for r in range(2)]
    if b is not None:
        for i in sorted(users,key=lambda i:(g[i]*ds[i],i)):
            if all(used[r]+users[i][0][r]<=caps[r]*(1-b) for r in range(2)):
                cutoff=g[i]*ds[i];g[i]+=1
                for r in range(2):used[r]+=users[i][0][r]
    for i in users:users[i][1]=g[i]
    return h,cutoff,used


def main():
    p=Path(__file__).resolve().parent
    engine=module(Path(__file__).resolve().parents[3]/'experiments/pilots/failure-time-extension/run_dynamic.py','cutoff_oracle_engine')
    caps=(F(500),F(750));ratio=F(2,3);checks=0;ties=denials=no_cutoff=0
    for b in (None,F(1,40),F(1,25),F(1,20),F(3,50),F(3,40),F(1,10)):
        rng=random.Random(31891)
        demands=[(rng.randrange(1,26),rng.randrange(1,26)) for _ in range(8)]
        users={i:[d,0] for i,d in enumerate(demands)}
        h,c,used=full(users,caps,b);reference=used.copy()
        policy=Policy('oracle',engine,ratio,caps,demands,b,arrival_rule='cutoff' if b is not None else 'floor')
        next_id=8;t=0.;attempts=extras=denied=0
        for _ in range(1500):
            t+=rng.expovariate(3)
            if len(users)>1 and (rng.random()<.5 or len(users)>15):
                i=rng.choice(list(users));d,g=users.pop(i)
                for r in range(2):used[r]-=g*d[r]
                event=(t,'departure',i,d)
                reset=all(10*used[r]<9*reference[r] for r in range(2) if reference[r]>0)
            else:
                i=next_id;next_id+=1;d=(rng.randrange(1,26),rng.randrange(1,26))
                ds=max(F(d[r],1)/caps[r] for r in range(2));g=int(h/ds)
                users[i]=[d,0]
                reset=g==0 or not all(used[r]+g*d[r]<=caps[r] for r in range(2))
                if not reset:
                    if b is not None:
                        no_cutoff+=int(c is None)
                        if c is not None and g*ds<=c:
                            ties+=int(g*ds==c)
                            if all(used[r]+(g+1)*d[r]<=caps[r] for r in range(2)):
                                g+=1;extras+=1
                            else:denied+=1;denials+=1
                    users[i][1]=g
                    for r in range(2):used[r]+=g*d[r]
                event=(t,'arrival',i,d)
            if reset:h,c,used=full(users,caps,b);reference=used.copy();attempts+=1
            policy.step(event)
            assert not policy.failed and policy.used==used and policy.reference==reference
            assert policy.attempts==attempts and policy.arrival_extras==extras and policy.extra_fit_denials==denied
            assert {i:u.tasks for i,u in policy.users.items()}=={i:u[1] for i,u in users.items()}
            if b is not None:
                assert (None if policy.cutoff is None else F(policy.cutoff,1)/(ratio.numerator*caps[1]))==c
            checks+=1
    out=Path(__file__).resolve().parents[3]/'experiments/pilots'/'reserve-refinement'
    s=json.loads((out/'summary.json').read_text());old=json.loads((Path(__file__).resolve().parents[3]/'obsoloted-trajectories/incremental-drf/results/summary.json').read_text())
    for r in s['runs']:
        prev=next(x for x in old['runs'] if x['run']==r['run'])
        assert r['trace_sha256']==prev['trace_sha256'] and r['events']==prev['events']
        a=r['policies']['dpdrf'];z=prev['dpdrf']
        assert a['full_recomputations']==z['full_recomputations']
        for j in range(2):assert math.isclose(a['utilization'][j],z['utilization'][j],rel_tol=1e-12)
        for key in ('minimum_average_share','integrated_share'):
            assert math.isclose(a['completed_sessions'][key],z['completed_sessions'][key],rel_tol=1e-10)
    prior=json.loads((Path(__file__).resolve().parents[3]/'experiments/pilots'/'reserve-search/summary.json').read_text())
    matched=0
    for run in s['runs']:
        oldrun=next(r for r in prior['runs'] if r['run']==run['run'])
        assert run['horizon']==100 and all(not v['failed'] for v in run['policies'].values())
        for name in ('cutoff_reserve_5','cutoff_reserve_7p5','cutoff_reserve_10'):
            a,z=run['policies'][name],oldrun['policies'][name]
            for key in ('full_recomputations','arrival_recomputations','departure_recomputations','incumbent_starts','incumbent_stops','arrival_extra_tasks','extra_denied_but_base_admitted','base_distributions_below_reserve'):
                assert a[key]==z[key],(name,key)
            for j in range(2):assert math.isclose(a['utilization'][j],z['utilization'][j],rel_tol=1e-12)
            matched+=1
    windows={};records=0;account={}
    caps=list(map(float,map(F,s['capacity_exact'])))
    for r in csv.DictReader((out/'users.csv').open()):
        key=(r['run'],r['user_id']);v=(r['arrival'],r['end'],r['completed'])
        if key in windows:assert windows[key]==v
        else:windows[key]=v
        records+=1
        k=(int(r['run']),r['policy'])
        v=account.setdefault(k,[0.,0.,0.])
        for j in range(2):v[j]+=float(r['integrated_tasks'])*int(r[f'd_{j+1}'])/caps[j]
        v[2]+=float(r['integrated_share'])
    assert records==7*len(windows)
    for (run,name),v in account.items():
        saved=s['runs'][run]['policies'][name]
        for j in range(2):assert math.isclose(v[j],saved['integrated_utilization'][j],rel_tol=1e-9)
        assert math.isclose(v[2],saved['all_observed']['integrated_share'],rel_tol=1e-9)
    result=dict(repeated_reserve_policy_runs_matched=matched,independent_user_resource_integral_checks=len(account)*2,status='passed' ,independent_dynamic_events=checks,
        exact_cutoff_ties_exercised=ties,eligible_extra_denials_exercised=denials,
        no_cutoff_arrivals_exercised=no_cutoff,historical_traces_and_control_runs_matched=4,
        matched_users=len(windows),service_conservation='asserted by tracker in each run/policy')
    (out/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
