#!/usr/bin/env python3
"""Complete the zero-reserve sweep, reusing the twelve saved catch-up trials."""
import argparse
import copy
import csv
import gzip
import hashlib
import json
import math
import statistics
import shutil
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
from run_sweep_batch import quantiles, write_json


def relative_calibration(engine, ratio, caps, demands, saved):
    """Anchor paired reserve/no-reserve kernel ratios to saved CPU calibration."""
    result = copy.deepcopy(saved)
    measurements = {}
    for n in (100, 200, 400):
        ds = (demands*((n+len(demands)-1)//len(demands)))[:n]
        cs = tuple(c*n/len(demands) for c in caps)
        samples = {'reserved': [], 'unreserved': []}
        for rep in range(31):
            order = [('reserved', F(3,40)), ('unreserved', F(0))]
            if rep % 2:
                order.reverse()
            for label, reserve in order:
                users = {i: engine.User(d, engine.weight(d, ratio)) for i,d in enumerate(ds)}
                start = time.process_time_ns()
                timed.extended(engine, users, cs, reserve)
                seconds = (time.process_time_ns()-start)/1e9
                if rep:
                    samples[label].append(seconds)
        factor = statistics.median(samples['unreserved'])/statistics.median(samples['reserved'])
        key = result['by_population'][str(n)]
        key['full_dpdrf_seconds'] *= factor
        measurements[str(n)] = dict(full_kernel_ratio=factor, samples=samples)
    result['reserve_full_cost_adjustment'] = measurements
    result['scope'] = ('Saved sweep calibration, with only full-DPDRF cost multiplied by '
                       'paired current unreserved/reserved kernel timing ratios. '
                       'All dispatch costs retained. Prototype sensitivity, not production timings.')
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    ap.add_argument('--source', type=Path, default=here/'sweep-batch-01')
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists():
        raise SystemExit('Choose a fresh output directory')
    args.output.mkdir(parents=True)
    config = dict(source=str(args.source.name), spreads=['0.05','0.15','0.25'], capacities=[1,2,4],
                  repetitions=[0,1], timing=['zero','one_second','one_minute'],
                  reserve='0', arrival_rule='cutoff', horizon=10,
                  historical_policies='Reused from saved sweep, not regenerated',
                  status='running')
    write_json(args.output/'protocol.json', config)
    engine = module(Path(__file__).resolve().parents[2]/'experiments/pilots/failure-time-extension/run_dynamic.py', 'unreserved_engine')
    began = time.perf_counter()
    previous = here/'unreserved-catchup-results'
    summaries = json.loads((previous/'summary.json').read_text())['results']
    checks = json.loads((previous/'validation.json').read_text())
    assert len(summaries) == len(checks) == 12
    reused = {f"s0.15-c{cap}-r{rep}" for cap in (1,4) for rep in (0,1)}
    for case in sorted(reused):
        assert (previous/case/'users.csv.gz').exists(), 'Extract historical archive first'
        shutil.copytree(previous/case, args.output/case)
    config.update(reused_policy_trials=12, new_policy_trials=42,
                  total_policy_trials=54, reused_cases=sorted(reused))
    write_json(args.output/'protocol.json', config)
    write_json(args.output/'summary.json', dict(results=summaries))
    write_json(args.output/'validation.json', checks)
    for rep in (0,1):
        for spread in ('0.05','0.15','0.25'):
            work = args.source/f'workload-s{spread}-r{rep}'
            demand_spec = json.loads((work/'demands.json').read_text())
            demands = demand_spec['demands']
            ratio = F(demand_spec['calibration']['balanced_ratio_exact'])
            with gzip.open(work/'trace.json.gz','rt') as f:
                trace = json.load(f)
            digest = hashlib.sha256(''.join(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'
                                          for t,kind,i,d in trace).encode()).hexdigest()
            assert digest == demand_spec['trace_sha256']
            for cap in (1,2,4):
                case = args.source/f's{spread}-c{cap}-r{rep}'
                if case.name in reused:
                    continue
                destination = args.output/case.name
                destination.mkdir()
                meta = json.loads((case/'workload.json').read_text())
                caps = tuple(map(F, meta['capacities_exact']))
                saved = json.loads((case/'calibration.json').read_text())
                old_results = json.loads((case/'summary.json').read_text())['results']
                costs = relative_calibration(engine,ratio,caps,demands,saved)
                write_json(destination/'calibration.json',costs)
                write_json(destination/'workload.json',meta)
                records_all = []
                full_all = []
                for label,seconds in [('zero',math.inf),('one_second',1.),('one_minute',60.)]:
                    # Default-reserve replay checks that the parameterization did not
                    # alter the existing policy, events, observation window or costs.
                    control, _, _, _ = timed.trial(trace,'dpdrf',engine,ratio,caps,demands,
                                                   saved,seconds,10.)
                    old = next(x for x in old_results if x['policy']=='dpdrf' and x['timing']==label)
                    for key in ('utilization_percent','controller_busy_percent','full_attempts',
                                'scheduler_stops','starts_excluding_initial','mean_wait_served'):
                        assert control[key] == old[key], (case.name,label,key)
                    result,records,_,state = timed.trial(trace,'dpdrf',engine,ratio,caps,demands,
                                                        costs,seconds,10.,reserve=F(0))
                    if result['failed'] or result['horizon'] != 10.:
                        write_json(destination/'failure.json',result)
                        raise RuntimeError('Unmatched failure horizon: stop and assess before pooling')
                    completed = [r for r in records if r['completed']]
                    assert all(math.isclose(r['average_share']*r['observed_duration'],
                                           r['integrated_share'],rel_tol=1e-10,abs_tol=1e-13)
                               for r in records)
                    assert state.used == [sum(u.tasks*u.d[r] for u in state.users.values()) for r in range(2)]
                    assert all(0<=state.used[r]<=int(caps[r]) for r in range(2))
                    if label == 'zero':
                        oracle = Policy('oracle',engine,ratio,caps,demands,F(0),arrival_rule='cutoff')
                        for event in trace:
                            oracle.step(event)
                        oracle.advance(10.)
                        assert state.used == oracle.used
                        assert all(state.users[i].tasks == oracle.users[i].tasks for i in state.users)
                        assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(state.area,oracle.area))
                        assert result['full_attempts'] == oracle.attempts
                    result.update(meta,policy='unreserved_dpdrf',timing=label,
                                  J=quantiles([r['integrated_share'] for r in completed]),
                                  session_average=quantiles([r['average_share'] for r in completed]))
                    for row in records:
                        row.update(policy='unreserved_dpdrf',timing=label)
                    full = result.pop('full_records')
                    for row in full:
                        row.update(policy='unreserved_dpdrf',timing=label)
                    full_all.extend(full)
                    records_all.extend(records)
                    summaries.append(result)
                    checks.append(dict(case=case.name,timing=label,default_replay_exact=True,
                                       zero_time_oracle=label=='zero',feasibility=True,
                                       service_integral_identity=True))
                    print(json.dumps(dict(case=case.name,timing=label,
                                          utilization=result['utilization_percent'],
                                          full_attempts=result['full_attempts'],
                                          busy=result['controller_busy_percent'],
                                          elapsed=time.perf_counter()-began)),flush=True)
                with gzip.open(destination/'users.csv.gz','wt',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=list(records_all[0]))
                    w.writeheader();w.writerows(records_all)
                with gzip.open(destination/'full_allocations.json.gz','wt') as f:
                    json.dump(full_all,f)
                write_json(args.output/'summary.json',dict(results=summaries))
                write_json(args.output/'validation.json',checks)
    assert len(summaries) == len(checks) == 54
    config.update(status='complete',wall_seconds=time.perf_counter()-began)
    write_json(args.output/'protocol.json',config)


if __name__ == '__main__':
    main()

