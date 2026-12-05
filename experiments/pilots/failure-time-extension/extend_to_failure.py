"""Continue original seeded trajectories toward failure within a wall budget."""
import argparse
import importlib.util
import json
import time
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine',type=Path,default=Path(__file__).resolve().parent/'run_dynamic.py')
    p.add_argument('--static-results',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    p.add_argument('--output',type=Path,default=Path('results'))
    p.add_argument('--wall-seconds',type=float,default=155.)
    options=p.parse_args()
    spec=importlib.util.spec_from_file_location('dpdrf_engine',options.engine)
    engine=importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name]=engine
    spec.loader.exec_module(engine)
    start=time.monotonic()
    args=SimpleNamespace(seed=20261123,arrival_rate=200.,departure_rate=1.,
                         horizon=float('inf'),k='1.999',wall_deadline=start+options.wall_seconds)
    static,ratio,capacities,demands=engine.load_inputs(options.static_results,F(args.k))
    runs=[]; intervals=[]; attempts=[]
    maximum_runs=1
    rep=0
    while rep<maximum_runs and time.monotonic()<args.wall_deadline:
        row,its,ats=engine.trial(rep,args,static,ratio,capacities,demands)
        runs.append(row);intervals.extend(its);attempts.extend(ats)
        elapsed=time.monotonic()-start
        print(f"finished run={rep}, failed={row['failed']}, simulated_time={row['observed_duration']:.6g}, elapsed={elapsed:.2f}s",flush=True)
        if rep==0 and row['failed'] and elapsed<30:
            maximum_runs=4
        if row['wall_censored']:
            break
        rep+=1
    options.output.mkdir(parents=True,exist_ok=True)
    engine.csv_file(options.output/'runs.csv',runs)
    engine.csv_file(options.output/'intervals.csv',intervals)
    engine.csv_file(options.output/'attempts.csv',attempts)
    summary={'parameters':{'initial_k':'1.999','arrival_rate':200.,'departure_rate':1.,
                           'initial_users':len(demands),'initial_run':0,'master_seed':20261123,
                           'wall_limit_seconds':options.wall_seconds,'simulated_horizon':None,
                           'expand_only_if_first_failure_within_seconds':30,'maximum_expanded_runs':4},
             'elapsed_wall_seconds':time.monotonic()-start,
             'runs_started':len(runs),'failures':sum(x['failed'] for x in runs),
             'runs':runs,'intervals_saved':len(intervals),'attempts_saved':len(attempts)}
    (options.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
