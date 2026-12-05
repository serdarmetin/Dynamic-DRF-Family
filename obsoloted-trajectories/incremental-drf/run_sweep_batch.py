#!/usr/bin/env python3
"""First sweep batch: demand spread x capacity, independently sampled workloads."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import statistics
import time
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'implementations/python'))
from scheduling_reference import trial
from legacy_python_calibration import calibrate
from run_comparison import module,Incremental
from run_extended import Policy


def quantiles(values):
    v=sorted(values)
    if not v:return {}
    return {name:v[max(0,math.ceil(q*len(v))-1)] for name,q in
            [('minimum',0),('p01',.01),('p05',.05),('p10',.1),('median',.5),('p90',.9),('p95',.95),('p99',.99)]}


def moments(values):
    return dict(count=len(values),mean=statistics.mean(values) if values else None,
                sample_sd=statistics.stdev(values) if len(values)>1 else None)


def write_json(path,data):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(data,indent=2)+'\n');temporary.replace(path)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();out=args.output
    if out.exists():raise SystemExit('Choose a fresh output directory')
    out.mkdir(parents=True)
    here=Path(__file__).resolve().parent;root=Path(__file__).resolve().parents[2]/'experiments'
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','sweep_engine')
    matched=module(Path(__file__).resolve().parents[2]/'experiments/pilots/matched-pdrf/run_matched.py','sweep_matched')
    static=module(Path(__file__).resolve().parents[2]/'experiments/pilots'/'capacity-buffer/run_pilot.py','sweep_static')
    config=dict(spreads=['0.05','0.15','0.25'],capacity_multipliers=[1,2,4],
        independent_workloads=2,initial_users=200,generation_center=.5,reference_grid=10000,
        arrival_rate=200,departure_hazard=1,horizon=10,
        timing_mappings=dict(zero=None,one_second=1,one_minute=60),
        initial_k_base='1.5',reserve='0.075',departure_drop='0.10',
        demand_seed_base=2026112700,event_seed=20261127,
        replication='Each replicate regenerates its initial pool and arrival demands; '
                    'capacity and policy comparisons reuse the same demand/session trace.',
        status='running')
    write_json(out/'protocol.json',config)
    started=time.perf_counter();allresults=[];cases=[]
    for rep in range(2):
        for sigma in config['spreads']:
            seed=config['demand_seed_base']+rep
            demands=static.generate(200,seed,10000,.5,float(sigma))
            base,ratios,ds,calibration=static.balance(demands,seed+1000)
            ratio=F(calibration['balanced_ratio_exact'])
            spec={'parameters':dict(reference_grid=10000,mu=.5,sigma=float(sigma))}
            trace=list(matched.event_stream(engine,spec,demands,rep,config['event_seed'],200.,1.,10.))
            digest=hashlib.sha256(''.join(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'
                                        for t,kind,i,d in trace).encode()).hexdigest()
            workload=out/f'workload-s{sigma}-r{rep}';workload.mkdir()
            with gzip.open(workload/'trace.json.gz','wt') as f:json.dump(trace,f)
            write_json(workload/'demands.json',dict(demands=demands,calibration=calibration,seed=seed,
                trace_sha256=digest,generation_parameters=spec['parameters']))
            for capacity in (1,2,4):
                case=out/f's{sigma}-c{capacity}-r{rep}';case.mkdir()
                caps=tuple(v*F('1.5')*capacity for v in base)
                costs=calibrate(engine,ratio,caps,demands)
                write_json(case/'calibration.json',costs)
                shares=[float(max(F(d[r])/caps[r] for r in range(2))) for d in demands]
                metadata=dict(spread=float(sigma),capacity_multiplier=capacity,replicate=rep,
                    initial_k=str(F('1.5')*capacity),capacities_exact=list(map(str,caps)),
                    initial_ds_mean=statistics.mean(shares),initial_ds_sd=statistics.pstdev(shares),
                    initial_ds_cv=statistics.pstdev(shares)/statistics.mean(shares),
                    trace_sha256=digest,workload='../'+workload.name)
                write_json(case/'workload.json',metadata)
                results=[];checks=[];fullrows=[]
                with gzip.open(case/'users.csv.gz','wt',newline='') as file:
                    writer=None
                    for label,seconds in [('zero',math.inf),('one_second',1.),('one_minute',60.)]:
                        # Rotate policy execution order across conditions. Saved costs
                        # and the simulated event order do not depend on run order.
                        policies=['dpdrf','reset_drf','nonreset_drf']
                        shift=(rep+capacity+len(results))%3
                        for policy in policies[shift:]+policies[:shift]:
                            kind='dpdrf' if policy=='dpdrf' else 'drf'
                            result,records,_,state=trial(trace,kind,engine,ratio,caps,demands,
                                costs,seconds,10.,reset_enabled=policy!='nonreset_drf')
                            full=result.pop('full_records')
                            if result['failed'] or result['horizon']!=10.:
                                write_json(case/'failure.json',result)
                                raise RuntimeError('Guarantee failure requires matched stopping-window handling; '
                                                   'stop rather than pool unequal observation horizons.')
                            completed=[r for r in records if r['completed']]
                            served=[r['waiting_to_first'] for r in completed if r['waiting_to_first'] is not None]
                            durations=[b['time']-a['time'] for a,b in zip(full,full[1:])]
                            interval_u=[[(b['area'][r]-a['area'][r])/(b['time']-a['time'])
                                         for a,b in zip(full,full[1:]) if b['time']>a['time']]
                                        for r in range(2)]
                            applied=[r for r in full if not r['initial']]
                            result.update(metadata,policy=policy,timing=label,
                                J=quantiles([r['integrated_share'] for r in completed]),
                                session_average=quantiles([r['average_share'] for r in completed]),
                                waiting=quantiles(served),served_completed=len(served),
                                positive_wait=moments([v for v in served if v>0]),
                                completed_allocation_interval_duration=moments(durations),
                                completed_interval_utilization=[moments(v) for v in interval_u],
                                attempts_per_time=result['full_attempts']/10.,
                                recomputation_starts_per_success=moments([r['recomputation_starts'] for r in applied]),
                                recomputation_stops_per_success=moments([r['recomputation_stops'] for r in applied]),
                                terminal_utilization=[state.used[r]/float(caps[r]) for r in range(2)],
                                terminal_initial_full_completed=bool(not state.initial))
                            if policy=='nonreset_drf':
                                assert state.attempts==0 and state.stops==0
                            if label=='zero' and policy in ('dpdrf','nonreset_drf'):
                                if policy=='dpdrf':
                                    oracle=Policy('oracle',engine,ratio,caps,demands,F('0.075'),arrival_rule='cutoff')
                                else:oracle=Incremental(engine,ratio,caps,demands)
                                for event in trace:oracle.step(event)
                                oracle.advance(10.)
                                assert state.used==oracle.used
                                assert all(state.users[i].tasks==oracle.users[i].tasks for i in state.users)
                                assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(state.area,oracle.area))
                                checks.append(dict(policy=policy,zero_matches_existing_oracle=True))
                            assert state.used==[sum(u.tasks*u.d[r] for u in state.users.values()) for r in range(2)]
                            for row in records:row.update(policy=policy,timing=label)
                            if writer is None:writer=csv.DictWriter(file,fieldnames=list(records[0]));writer.writeheader()
                            writer.writerows(records)
                            for row in full:row.update(policy=policy,timing=label)
                            fullrows.extend(full)
                            results.append(result);allresults.append(result)
                with gzip.open(case/'full_allocations.json.gz','wt') as f:json.dump(fullrows,f)
                write_json(case/'summary.json',dict(metadata=metadata,results=results))
                write_json(case/'validation.json',checks)
                cases.append(dict(case=case.name,elapsed_seconds=time.perf_counter()-started))
                write_json(out/'progress.json',dict(completed_cases=len(cases),total_cases=18,cases=cases,
                                                   elapsed_seconds=time.perf_counter()-started))
                write_json(out/'summary.json',dict(protocol=config,results=allresults,completed_cases=len(cases)))
                print(json.dumps(dict(completed=len(cases),case=case.name,elapsed=time.perf_counter()-started,
                    one_second={r['policy']:r['utilization_percent'] for r in results if r['timing']=='one_second'})),flush=True)
    config['status']='complete';write_json(out/'protocol.json',config)
    write_json(out/'summary.json',dict(protocol=config,results=allresults,completed_cases=len(cases),wall_seconds=time.perf_counter()-started))
    print('COMPLETE '+str(time.perf_counter()-started),flush=True)


if __name__=='__main__':main()

