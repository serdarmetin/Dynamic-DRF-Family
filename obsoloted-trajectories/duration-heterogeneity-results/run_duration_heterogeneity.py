#!/usr/bin/env python3
"""Authorized matched duration-mixture pilot; allocation policies unchanged."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import random
import time
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'implementations/python'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf'))
from run_comparison import module
import scheduling_reference as timed
from run_extended import Policy
from run_comparison import Incremental
from run_sweep_batch import write_json

POLICIES = ('dpdrf','unreserved_dpdrf','reset_drf','nonreset_drf')
MEANS = {'short': 5/14, 'long': 25/7}


def workloads(engine, demands, parameters, rep, horizon):
    """Common arrivals, demands, base exponentials and independent type labels."""
    seed=20261127+4*rep
    arrivals=random.Random(seed);demand_rng=random.Random(seed+1)
    duration_rng=random.Random(seed+2);types=random.Random(20261127000+rep)
    draw=engine.sampler(parameters,demand_rng)
    population=[]
    for i,d in enumerate(demands):
        population.append(dict(user_id=i,arrival=0.,d=d,base=duration_rng.expovariate(1),
                               group='long' if types.random()<.2 else 'short',initial=1))
    t=arrivals.expovariate(200);i=len(demands)
    while t<horizon:
        population.append(dict(user_id=i,arrival=t,d=draw(),base=duration_rng.expovariate(1),
                               group='long' if types.random()<.2 else 'short',initial=0))
        t+=arrivals.expovariate(200);i+=1
    result={}
    for law in ('exponential','mixture'):
        trace=[];metadata={}
        for user in population:
            i=user['user_id'];a=user['arrival'];d=user['d']
            duration=user['base']*(MEANS[user['group']] if law=='mixture' else 1)
            metadata[i]=dict(user_id=i,arrival=a,group=user['group'],initial=user['initial'],
                             true_duration=duration,departure=a+duration,d=list(d))
            if not user['initial']:trace.append((a,'arrival',i,d))
            if a+duration<horizon:trace.append((a+duration,'departure',i,d))
        trace.sort(key=lambda e:(e[0],0 if e[1]=='departure' else 1,e[2]))
        result[law]=(trace,metadata)
    return result


def trial(trace,engine,ratio,caps,demands,costs,scale,horizon,policy,warmup=10):
    kind='dpdrf' if 'dpdrf' in policy else 'drf'
    reserve=F(0) if policy=='unreserved_dpdrf' else F(3,40)
    state=timed.Timed(kind,engine,ratio,caps,demands,costs,scale,
                      reset_enabled=policy!='nonreset_drf',reserve=reserve)
    index=0;reference=None
    while True:
        state.dispatch()
        ext=trace[index][0] if index<len(trace) else math.inf
        t=min(ext,state.done,horizon,warmup if reference is None else math.inf)
        if t==horizon:
            state.advance(t);break
        if reference is None and t==warmup:
            state.advance(t)
            reference=dict(area=state.area.copy(),busy=state.busy_time,
                           starts=state.starts,stops=state.stops,attempts=state.attempts)
            continue
        if ext<=state.done:
            state.external(trace[index]);index+=1
        else:state.complete()
        if state.failed:break
    result,records=state.finish(state.now)
    result['horizon']=state.now
    if reference is not None and state.now>warmup:
        result.update(postwarmup_utilization_percent=[100*(state.area[r]-reference['area'][r])/(state.now-warmup)
                                                      for r in range(2)],
                      postwarmup_busy_percent=100*(state.busy_time-reference['busy'])/(state.now-warmup),
                      postwarmup_starts=state.starts-reference['starts'],
                      postwarmup_stops=state.stops-reference['stops'],
                      postwarmup_attempts=state.attempts-reference['attempts'],
                      first10_utilization_percent=[100*a/warmup for a in reference['area']],
                      first10_busy_percent=100*reference['busy']/warmup)
    return result,records,state


def zero_check(trace,engine,ratio,caps,demands,costs):
    prefix=[e for e in trace if e[0]<1]
    for policy in ('dpdrf','unreserved_dpdrf','nonreset_drf'):
        result,_,state=trial(prefix,engine,ratio,caps,demands,costs,math.inf,1.,policy)
        if policy=='nonreset_drf':oracle=Incremental(engine,ratio,caps,demands)
        else:oracle=Policy('oracle',engine,ratio,caps,demands,
                           F(0) if policy=='unreserved_dpdrf' else F(3,40),arrival_rule='cutoff')
        for e in prefix:oracle.step(e)
        oracle.advance(1.)
        assert not result['failed']
        assert state.used==oracle.used
        assert all(state.users[i].tasks==oracle.users[i].tasks for i in state.users)
        assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(state.area,oracle.area))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    here=Path(__file__).resolve().parent
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();out=args.output
    if out.exists():raise SystemExit('Choose a fresh output directory')
    out.mkdir(parents=True)
    config=dict(status='running',horizon=50,warmup=10,arrival_rate=200,mean_duration=1,
                long_probability=.2,short_mean=MEANS['short'],long_mean=MEANS['long'],
                within_type='exponential',spread=.15,capacity_multipliers=[1,4],repetitions=[0,1],
                initial_users=200,initial_types='same arrival mixture, not equilibrium population',
                timing=dict(one_second=1,one_minute=60),policies=POLICIES,
                demand_duration_independence=True,matched_arrivals_and_demands=True,
                calibration='Reuse original reserved/DRF and saved unreserved catch-up costs unchanged')
    write_json(out/'protocol.json',config)
    engine=module(Path(__file__).resolve().parents[2]/'experiments/pilots/failure-time-extension/run_dynamic.py','duration_engine')
    started=time.perf_counter();summaries=[];checks=[];prefix_checks=[]
    for rep in (0,1):
        original=Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf/sweep-batch-01'/f'workload-s0.15-r{rep}'
        source=json.loads((original/'demands.json').read_text())
        demands=source['demands'];ratio=F(source['calibration']['balanced_ratio_exact'])
        work=workloads(engine,demands,source['generation_parameters'],rep,50.)
        # The homogeneous baseline extends exactly the original 10-unit trace.
        with gzip.open(original/'trace.json.gz','rt') as f:old_trace=json.load(f)
        baseline=[e for e in work['exponential'][0] if e[0]<10]
        assert json.loads(json.dumps(baseline))==old_trace
        for law,(trace,users) in work.items():
            folder=out/f'workload-{law}-r{rep}';folder.mkdir()
            with gzip.open(folder/'trace.json.gz','wt') as f:json.dump(trace,f)
            with gzip.open(folder/'sessions.json.gz','wt') as f:json.dump(users,f)
            write_json(folder/'demands.json',source)
        for cap in (1,4):
            name=f's0.15-c{cap}-r{rep}';case=out/name;case.mkdir()
            basecase=Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf/sweep-batch-01'/name
            meta=json.loads((basecase/'workload.json').read_text())
            caps=tuple(map(F,meta['capacities_exact']))
            reserved=json.loads((basecase/'calibration.json').read_text())
            unreserved=json.loads((Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf/unreserved-catchup-results'/name/'calibration.json').read_text())
            write_json(case/'calibration.json',dict(reserved=reserved,unreserved=unreserved))
            write_json(case/'workload.json',meta)
            old=json.loads((basecase/'summary.json').read_text())['results']
            old+=json.loads((Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf/unreserved-catchup-results'/'summary.json').read_text())['results']
            for law,(trace,_) in work.items():
                zero_check(trace,engine,ratio,caps,demands,reserved)
                checks.append(dict(case=name,law=law,zero_cost_prefix_oracles=3))
            for label,seconds in [('one_second',1.),('one_minute',60.)]:
                trials=[]
                # Discover the earliest failure, then enforce a common endpoint
                # across both duration laws and all four policies if necessary.
                end=50.
                for law,(trace,users) in work.items():
                    for policy in POLICIES:
                        costs=unreserved if policy=='unreserved_dpdrf' else reserved
                        result,records,state=trial(trace,engine,ratio,caps,demands,costs,seconds,50.,policy)
                        end=min(end,result['horizon'])
                        trials.append((law,policy,result,records))
                        print(json.dumps(dict(case=name,law=law,timing=label,policy=policy,
                                              utilization=result['utilization_percent'],failed=result['failed'],
                                              elapsed=time.perf_counter()-started)),flush=True)
                for law,policy,result,records in trials:
                    discovered_failure=bool(result['failed'])
                    if end<50.:
                        costs=unreserved if policy=='unreserved_dpdrf' else reserved
                        result,records,_=trial(work[law][0],engine,ratio,caps,demands,costs,seconds,end,policy)
                    assert result['horizon']==end
                    if law=='exponential' and end>10:
                        previous=next(r for r in old if r['policy']==policy and r['timing']==label and
                                      r['capacity_multiplier']==cap and r['replicate']==rep)
                        assert result['first10_utilization_percent']==previous['utilization_percent']
                        assert result['first10_busy_percent']==previous['controller_busy_percent']
                        prefix_checks.append(dict(case=name,policy=policy,timing=label,exact=True))
                    sessions=work[law][1]
                    for row in records:
                        info=sessions[row['user_id']]
                        row.update(group=info['group'],true_duration=info['true_duration'],law=law,
                                   policy=policy,timing=label,replicate=rep,capacity_multiplier=cap)
                    full=result.pop('full_records')
                    result.update(law=law,policy=policy,timing=label,replicate=rep,capacity_multiplier=cap,
                                  common_horizon=end,discovered_failure=discovered_failure,
                                  censored_by_guarantee_failure=end<50.)
                    destination=case/f'{law}-{label}-{policy}'
                    with gzip.open(str(destination)+'-users.csv.gz','wt',newline='') as f:
                        writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
                    with gzip.open(str(destination)+'-full.json.gz','wt') as f:json.dump(full,f)
                    write_json(Path(str(destination)+'-summary.json'),result)
                    summaries.append(result)
                    write_json(out/'summary.json',dict(results=summaries))
                write_json(out/'validation.json',dict(zero_checks=checks,baseline_prefix_replays=prefix_checks))
    assert len(summaries)==64 and len(prefix_checks)==32 and len(checks)==8
    config.update(status='complete',wall_seconds=time.perf_counter()-started,
                  policy_trials=len(summaries),zero_oracle_checks=24,baseline_prefix_replays=32)
    write_json(out/'protocol.json',config)


if __name__=='__main__':main()

