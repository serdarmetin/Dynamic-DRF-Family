import gzip
import json
import statistics
from pathlib import Path

root = Path(__file__).resolve().parent
results = []
for case in sorted(root.glob('r[01]')):
    for policy in ('drf', 'rdrf'):
        trace_path = case / f'{policy}.jsonl.gz'
        if policy == 'drf' and not trace_path.exists():
            trace_path = case / 'nrdrf.jsonl.gz'
        with gzip.open(trace_path, 'rt') as stream:
            records = [json.loads(line) for line in stream]
        states = {row['time']: dict(row['counts']) for row in records
                  if row['type'] == 'checkpoint'}
        users = {row['user_id']: row for row in records if row['type'] == 'user'}
        base = states[10]
        retention = {}
        for time, state in sorted(states.items()):
            if time <= 10:
                continue
            survivors = [i for i, tasks in base.items() if tasks and i in state]
            retention[time] = dict(
                active=len(state), survivors=len(survivors),
                hold_or_gain=sum(state[i]>=base[i] for i in survivors),
                tasks_before=sum(base[i] for i in survivors),
                tasks_after=sum(state[i] for i in survivors),
                incumbent_share_percent=100*statistics.mean(
                    state[i]*users[i]['ds'] for i in survivors),
                newcomer_share_percent=100*statistics.mean(
                    tasks*users[i]['ds'] for i,tasks in state.items()
                    if users[i]['arrival'] >= 10))
        phases = {}
        for start in (8, 10, 12):
            group = [u for u in users.values() if start <= u['arrival'] < start+2]
            served = [u for u in group if u['waiting_to_first'] is not None]
            phases[start] = dict(
                arrivals=len(group),
                served_within_25_ms_percent=100*sum(
                    u['waiting_to_first'] <= .025 for u in served)/len(group),
                median_wait_ms=1000*statistics.median(u['waiting_to_first'] for u in served),
                departed_unserved=sum(u['completed'] and u['never_served'] for u in group))
        results.append(dict(seed=case.name, policy=policy, active_at_switch=len(base),
                            served_at_switch=sum(bool(tasks) for tasks in base.values()),
                            retention=retention, cohorts=phases))
print(json.dumps(results, indent=2))
