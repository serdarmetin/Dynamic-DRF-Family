#!/usr/bin/env python3
"""Postprocess existing logs only: no random draws, event generation or policy execution."""
import csv
import json
import math
from fractions import Fraction as F
from pathlib import Path

p=Path(__file__).resolve().parent
root=Path(__file__).resolve().parents[3]/'experiments'
old=Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/results'
static=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results'
meta=json.loads((old/'summary.json').read_text())
capacities=tuple(F(x) for x in meta['capacity_exact'])
ratio=capacities[0]/capacities[1]
with (static/'demands_and_ratios.csv').open() as f:
    initial=[(int(r['d_1']),int(r['d_2'])) for r in csv.DictReader(f)]
saved=next(r for r in csv.DictReader((static/'capacity_sweep.csv').open())
           if r['k_exact']=='1999/1000')
initial_u=[float(saved[f'utilization_{j}']) for j in (1,2)]
attempts={(int(r['run']),int(r['event_index'])):r for r in csv.DictReader((old/'attempts.csv').open())
          if r['policy']=='dpdrf_10pct'}
intervals=[r for r in csv.DictReader((old/'intervals.csv').open()) if r['policy']=='dpdrf_10pct']
horizons={int(r['run']):float(r['observed_duration']) for r in csv.DictReader((old/'runs.csv').open())
          if r['policy']=='dpdrf_10pct'}


def relaxation(users, observed):
    # Algebraic decomposition at saved distributions. Does not allocate tasks.
    totals=[sum((F(d[r],max(d[0]*ratio.denominator,d[1]*ratio.numerator))
                 for d in users.values()),F(0)) for r in range(2)]
    target=min(capacities[r]/totals[r] for r in range(2) if totals[r])
    continuous=[float(target*totals[r]/capacities[r]) for r in range(2)]
    structural=[1-x for x in continuous]
    rounding=[continuous[r]-observed[r] for r in range(2)]
    assert min(rounding)>=-1e-10
    return structural,rounding


areas={key:[0.,0.] for key in ('actual','snapshot','structural','rounding','above_snapshot','below_snapshot')}
time=0.; last_run=None; snapshots=[]; events=0


def integrate(dt):
    global time
    time+=dt
    for r in range(2):
        base=1-baseline[r]; actual=1-used[r]; drift=actual-base
        areas['actual'][r]+=dt*actual
        areas['snapshot'][r]+=dt*base
        areas['structural'][r]+=dt*structural[r]
        areas['rounding'][r]+=dt*rounding[r]
        areas['above_snapshot'][r]+=dt*max(drift,0.)
        areas['below_snapshot'][r]+=dt*max(-drift,0.)


with (old/'events.csv').open() as f:
    for row in csv.DictReader(f):
        run=int(row['run']); t=float(row['time'])
        if run!=last_run:
            if last_run is not None:
                integrate(horizons[last_run]-now)
            users=dict(enumerate(initial)); now=0.
            used=initial_u.copy();baseline=used.copy()
            structural,rounding=relaxation(users,baseline)
            last_run=run
            snapshots.append(dict(run=run,time=0.,trigger='initial',
                                  residual=[1-x for x in baseline],
                                  structural=structural,rounding=rounding))
        integrate(t-now);now=t;events+=1
        i=int(row['user_id'])
        if row['event_type']=='departure':
            users.pop(i)
        else:
            users[i]=(int(row['d_1']),int(row['d_2']))
        used=[float(row[f'dpdrf_10pct_utilization_{j}']) for j in (1,2)]
        attempt=attempts.get((run,int(row['event_index'])))
        if attempt:
            assert attempt['success']=='1'
            baseline=used.copy()
            structural,rounding=relaxation(users,baseline)
            snapshots.append(dict(run=run,time=t,trigger=attempt['trigger'],
                                  residual=[1-x for x in baseline],
                                  structural=structural,rounding=rounding))
integrate(horizons[last_run]-now)
assert math.isclose(time,sum(horizons.values()),abs_tol=1e-9)
for r in range(2):
    saved_actual=sum(float(iv['duration'])-float(iv[f'integrated_utilization_{r+1}']) for iv in intervals)
    assert math.isclose(saved_actual,areas['actual'][r],abs_tol=1e-8)
    assert math.isclose(areas['actual'][r],areas['snapshot'][r]+areas['above_snapshot'][r]-areas['below_snapshot'][r],abs_tol=1e-8)
    assert math.isclose(areas['snapshot'][r],areas['structural'][r]+areas['rounding'][r],abs_tol=1e-8)
result=dict(scope='Saved four-run 10% DPDRF traces only; no new simulation or trigger counterfactual.',
            observed_time=time,events=events,snapshots=len(snapshots),
            time_weighted_fractions={k:[x/time for x in v] for k,v in areas.items()},
            signed_net_buffer_accumulation=[(areas['actual'][r]-areas['snapshot'][r])/time for r in range(2)],
            definition='actual residual = last-full-allocation residual + positive net accumulation - net depletion; accumulation/depletion are departures minus buffered arrivals, not departures alone',
            structural_definition='unused capacity at the unrounded PDRF target, due to the current resource-demand mix',
            rounding_definition='unrounded aggregate allocation minus measured integer allocation at a saved full distribution',
            warning='Last-full-allocation residual is held only as an accounting reference over its observed interval. This decomposition does not predict utilisation under a different trigger.')
(Path(__file__).resolve().parents[3]/'experiments/pilots'/'buffer-estimation/results/buffer_audit.json').write_text(json.dumps(result,indent=2)+'\n')
(Path(__file__).resolve().parents[3]/'experiments/pilots'/'buffer-estimation/results/buffer_snapshots.json').write_text(json.dumps(snapshots,indent=2)+'\n')
print(json.dumps(result,indent=2))
