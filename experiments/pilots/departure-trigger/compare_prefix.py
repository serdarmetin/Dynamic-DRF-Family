"""Matched first-100-time-unit comparison with the saved original run 0."""
import argparse
import csv
import json
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import run_policy as policy


def main():
    root=Path(__file__).resolve().parents[3]/'experiments'
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine',type=Path,default=root/'pilots/failure-time-extension'/'run_dynamic.py')
    p.add_argument('--static-results',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    p.add_argument('--baseline-runs',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots/low-buffer-recomputation/results/runs.csv')
    p.add_argument('--output',type=Path,default=Path('paired_first_100.json'))
    options=p.parse_args()
    with options.baseline_runs.open() as f:
        base=next(csv.DictReader(f))
    assert int(base['run'])==0 and float(base['observed_duration'])==100
    n=int(base['arrivals'])+int(base['departures'])
    args=SimpleNamespace(static_results=options.static_results,wall_seconds=20.,max_events=n)
    result=policy.simulate(args,policy.load_engine(options.engine))
    summary,_,_,_,trace,_=result
    assert summary['events']==n and not summary['failed']
    assert summary['arrivals']==int(base['arrivals'])
    assert summary['departures']==int(base['departures'])
    # Both policies have the same exogenous event stream. No further event
    # occurs before time 100; append that last constant-allocation segment.
    cap=[float(F(v)) for v in summary['capacities_exact']]
    utilization=[(summary['pooled_utilization'][r]*summary['observed_duration']
                  +(100-summary['observed_duration'])*trace[r][-1]/cap[r])/100 for r in range(2)]
    output={'horizon':100.,'same_total_events':n,
            'baseline':{'attempts':int(base['full_attempts']),
                        'utilization':[float(base['average_utilization_1']),float(base['average_utilization_2'])]},
            'with_utilization_trigger':{'attempts':summary['total_attempts'],
                'arrival_attempts':summary['arrival_attempts'],'departure_attempts':summary['departure_attempts'],
                'utilization':utilization},
            'scope':'Same first 100 time units and identical exogenous events; allocation held constant from last observed event to time 100.'}
    options.output.write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':
    main()
