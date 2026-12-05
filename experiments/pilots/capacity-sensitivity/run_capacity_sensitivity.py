#!/usr/bin/env python3
"""Three matched capacity settings, current cutoff extension, no parameter search."""
import csv
import gzip
import hashlib
import json
import time
from fractions import Fraction as F
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'implementations/python'))
from run_comparison import module, write_csv
from run_extended import Policy


def snapshot(p):
    return dict(duration=p.now, failed=int(p.failed), area=p.area.copy(),
                full_attempts=p.attempts,
                successful_recomputations=p.attempts-int(p.failed),
                arrival_attempts=p.arrival_attempts, departure_attempts=p.departure_attempts,
                buffered_arrivals=p.buffered, incumbent_starts=p.inc_starts,
                incumbent_stops=p.inc_stops, cpu_seconds=p.cpu_ns/1e9,
                base_below_reserve=p.below_reserve)


def pool(rows):
    duration=sum(r['duration'] for r in rows)
    out=dict(observed_duration=duration, failures=sum(r['failed'] for r in rows),
             utilization_percent=[100*sum(r['area'][j] for r in rows)/duration for j in range(2)])
    for key in ('full_attempts','successful_recomputations','arrival_attempts',
                'departure_attempts','buffered_arrivals','incumbent_starts',
                'incumbent_stops','cpu_seconds','base_below_reserve'):
        out[key]=sum(r[key] for r in rows)
    out['attempts_per_time']=out['full_attempts']/duration
    return out


def main():
    here=Path(__file__).resolve().parent
    out=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-sensitivity'
    if out.exists():
        raise SystemExit('Refusing to overwrite results')
    out.mkdir()
    root=Path(__file__).resolve().parents[3]/'experiments'
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','capacity_engine')
    matched=module(Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/run_matched.py','capacity_matched')
    settings=['1.001','1.5','1.999']
    inputs={k:engine.load_inputs(Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results',F(k)) for k in settings}
    static,ratio,_,demands=inputs[settings[0]]
    runs=[]; fullrows=[]; started=time.perf_counter()
    with gzip.open(out/'events.csv.gz','wt',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['run','event','time','kind','user_id','d_1','d_2','k0',
                                         'failed','used_1','used_2','full_attempts'])
        writer.writeheader()
        for run in range(4):
            policies={k:Policy(k,engine,ratio,inputs[k][2],demands,F('0.075'),arrival_rule='cutoff')
                      for k in settings}
            for k,p in policies.items():
                _,initial_k,_=engine.full_pdrf(p.users,p.caps)
                assert initial_k==F(k) and not p.failed
            digest=hashlib.sha256(); common=None
            for e,event in enumerate(matched.event_stream(engine,static,demands,run,20261123,200.,1.,100.),1):
                t,kind,uid,d=event
                digest.update(f'{t.hex()}|{kind}|{uid}|{d[0]}|{d[1]}\n'.encode())
                order=settings[e%3:]+settings[:e%3]
                for k in order:
                    p=policies[k]
                    if p.failed:
                        continue
                    clock=time.process_time_ns(); p.step(event)
                    p.cpu_ns+=time.process_time_ns()-clock
                    # Independently reconstruct resource occupancy after every live event.
                    if not p.failed:
                        assert p.used==[sum(u.tasks*u.d[r] for u in p.users.values()) for r in range(2)]
                        assert all(u.tasks>=1 for u in p.users.values())
                    writer.writerow(dict(run=run,event=e,time=t,kind=kind,user_id=uid,
                                         d_1=d[0],d_2=d[1],k0=k,failed=int(p.failed),
                                         used_1=p.used[0],used_2=p.used[1],full_attempts=p.attempts))
                if common is None and any(p.failed for p in policies.values()):
                    common={k:snapshot(p) for k,p in policies.items()}
                if all(p.failed for p in policies.values()):
                    break
            for p in policies.values():
                if not p.failed:
                    p.advance(100.)
            if common is None:
                common={k:snapshot(p) for k,p in policies.items()}
            own={k:snapshot(p) for k,p in policies.items()}
            for k,p in policies.items():
                reference=[0.,0.]
                for j,row in enumerate(p.full_rows):
                    fullrows.append(dict(run=run,k0=k,**row))
                    if row['success']:
                        end=p.full_rows[j+1]['time'] if j+1<len(p.full_rows) else p.now
                        for r in range(2):
                            reference[r]+=(end-row['time'])*(1-row[f'residual_{r+1}'])
                own[k]['postfull_reference_area']=reference
                own[k]['initial_residual_percent']=[100*p.full_rows[0][f'residual_{r+1}'] for r in range(2)]
            runs.append(dict(run=run,trace_sha256=digest.hexdigest(),events_generated=e,own=own,common=common))
            print(json.dumps(dict(run=run,elapsed=time.perf_counter()-started,
                                  duration={k:v['duration'] for k,v in own.items()},
                                  attempts={k:v['full_attempts'] for k,v in own.items()})),flush=True)
    pooled={scope:{k:pool([run[scope][k] for run in runs]) for k in settings} for scope in ('own','common')}
    for k in settings:
        duration=pooled['own'][k]['observed_duration']
        pooled['own'][k]['postfull_reference_percent']=[100*sum(run['own'][k]['postfull_reference_area'][r]
                                                               for run in runs)/duration for r in range(2)]
    summary=dict(parameters=dict(k0=settings,runs=4,horizon=100,arrival_rate=200,
                                 departure_hazard=1,reserve='0.075',departure_drop='0.10',
                                 seed=20261123,initial_users=200,arrival_rule='cutoff',
                                 generation_center=0.5,generation_spread=0.15),
                 capacities={k:list(map(str,inputs[k][2])) for k in settings},
                 initial_demands=demands,runs=runs,pooled=pooled,
                 timing='Event-transition process CPU excludes logging and independent occupancy checks; single Python executions.',
                 observation='Own stop = first guarantee failure or horizon; common stop = earliest such stop among three settings per trace.',
                 wall_seconds=time.perf_counter()-started)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    fields=list(dict.fromkeys(k for row in fullrows for k in row))
    with (out/'full_allocations.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(fullrows)
    (out/'validation.json').write_text(json.dumps(dict(initial_k_exact=True,
        live_event_occupancy_reconstruction=True,live_event_positive_service=True,
        exact_capacity_checks='Policy.step and exact Fraction full_pdrf assertions',
        shared_events=True,independent_runs=4),indent=2)+'\n')
    print(json.dumps(pooled,indent=2),flush=True)


if __name__=='__main__':
    main()
