#!/usr/bin/env python3
"""Non-resetting DRF on the saved capacity/timing traces and calibrations."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'implementations/python'))
from fractions import Fraction as F
from scheduling_reference import trial
from run_comparison import module, Incremental


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();out=args.output
    if out.exists():raise SystemExit('Choose a fresh output directory')
    out.mkdir(parents=True)
    here=Path(__file__).resolve().parent;root=Path(__file__).resolve().parents[2]/'experiments'
    engine=module(root/'pilots/failure-time-extension/run_dynamic.py','nonreset_engine')
    resultrows=[];userrows=[];eventrows=[];checks=[]
    for capacity in (1,2,4):
        saved=here/'timing-aware-results' if capacity==1 else here/'timing-capacity-results'/f'scale-{capacity}'
        spec=json.loads((saved/'summary.json').read_text())
        calibration=json.loads((saved/'calibration.json').read_text())
        _,ratio,caps,demands=engine.load_inputs(Path(__file__).resolve().parents[2]/'experiments/pilots'/'capacity-buffer/results',F('1.5')*capacity)
        assert list(map(str,caps))==spec['capacities']
        for run in range(2):
            with gzip.open(saved/f'trace_{run}.json.gz','rt') as f:
                trace=[(row[0],row[1],row[2],tuple(row[3])) for row in json.load(f)]
            digest=hashlib.sha256(''.join(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'
                                        for t,kind,i,d in trace).encode()).hexdigest()
            expected=next(r for r in spec['results'] if r['run']==run)
            assert digest==expected['trace_sha256']
            for timing,seconds in [('zero',math.inf),('1_second',1.),('60_seconds',60.)]:
                result,rows,events,state=trial(trace,'drf',engine,ratio,caps,demands,
                    calibration,seconds,10.,reset_enabled=False)
                result.pop('full_records')
                assert result['full_attempts']==0 and result['scheduler_stops']==0
                assert not result['failed'] and result['horizon']==10.
                assert result['completed_users']==expected['completed_users']
                result.update(capacity_multiplier=capacity,run=run,timing=timing,
                              policy='nonreset_drf',trace_sha256=digest)
                resultrows.append(result)
                for row in rows:row.update(capacity_multiplier=capacity,run=run,timing=timing,policy='nonreset_drf')
                userrows.extend(rows)
                for row in events:row.update(capacity_multiplier=capacity,run=run,timing=timing,policy='nonreset_drf')
                eventrows.extend(events)
                if timing=='zero':
                    oracle=Incremental(engine,ratio,caps,demands)
                    for event in trace:oracle.step(event)
                    oracle.advance(10.)
                    assert state.used==oracle.used
                    assert all(state.users[i].tasks==oracle.users[i].tasks for i in state.users)
                    assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(state.area,oracle.area))
                    checks.append(dict(capacity_multiplier=capacity,run=run,
                        zero_matches_original_incremental_drf=True,matched_trace_hash=True,
                        matched_completed_user_count=True))
                print(json.dumps(result),flush=True)
    for name,rows in [('users',userrows),('events',eventrows)]:
        keys=list(dict.fromkeys(k for row in rows for k in row))
        with gzip.open(out/f'{name}.csv.gz','wt',newline='') as f:
            w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(dict(results=resultrows,
        parameters=dict(capacity_multipliers=[1,2,4],runs=2,horizon=10,
                        seconds_per_unit=[None,1,60],calibration='reused, not remeasured',
                        trace_sources=['../timing-aware-results','../timing-capacity-results'],
                        policy='Initial fill only; no arrival/departure reset; skip infeasible; incumbents retain allocations')),
        indent=2)+'\n')
    (out/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')


if __name__=='__main__':main()

