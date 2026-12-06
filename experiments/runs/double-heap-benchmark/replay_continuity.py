import argparse
import json, os, statistics
from fractions import Fraction
from pathlib import Path
import sys

root=Path(__file__).resolve().parent
repo=root.parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--build',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args()
build=args.build.resolve()
output=args.output.resolve()
output.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(build))
from run_c import run

os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
archive=repo/'obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/experiments/runs/revised-execution-results/run/main'
cases=sorted(archive.glob('*-t1-*/workload.json'))
policies=[('two_heap_drf','balanced_drf',0),('dpdrf_0','dpdrf',0),('dpdrf_02','dpdrf',Fraction(1,50)),('dpdrf_04','dpdrf',Fraction(1,25)),('dpdrf_075','dpdrf',Fraction(3,40))]
results=[]
for j,path in enumerate(cases):
 w=json.loads(path.read_text())
 for name,executable,reserve in policies[j%5:]+policies[:j%5]:
  rows=run(build,executable,w['capacities'],w['initial_demands'],w['trace'],None,w['seconds_per_unit'],w['horizon'],reserve)
  summary,=(r for r in rows if r['type']=='summary')
  users=[u for u in rows if u['type']=='user']
  assert sum(u['user_scheduler_stops'] for u in users)==summary['scheduler_stops']
  cohort=[u for u in users if u['completed'] and not u['initial']]
  results.append(dict(case=path.parent.name,policy=name,completed_newcomers=len(cohort),newcomers_with_stops=sum(u['user_scheduler_stops']>0 for u in cohort),newcomers_with_service_gap=sum(u['waiting_to_first'] is not None and u['zero_service_duration']-u['waiting_to_first']>1e-12 for u in cohort),all_users_with_stops=sum(u['user_scheduler_stops']>0 for u in users),all_users=len(users)))
 (output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
print(len(results))
