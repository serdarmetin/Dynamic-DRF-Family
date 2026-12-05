#!/usr/bin/env python3
"""Empirical buffer descriptors from saved traces; no stochastic/policy execution."""
import csv
import json
import math
from fractions import Fraction as F
from pathlib import Path

p=Path(__file__).resolve().parent
root=Path(__file__).resolve().parents[3]/'experiments'; old=Path(__file__).resolve().parents[3]/'experiments/pilots/matched-pdrf/results'; static=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results'
meta=json.loads((old/'summary.json').read_text())
caps=tuple(F(x) for x in meta['capacity_exact']); capfloat=tuple(map(float,caps)); ratio=caps[0]/caps[1]
initial=[(int(r['d_1']),int(r['d_2'])) for r in csv.DictReader((static/'demands_and_ratios.csv').open())]
initial_row=next(r for r in csv.DictReader((static/'capacity_sweep.csv').open()) if r['k_exact']=='1999/1000')
initial_used=[float(initial_row[f'utilization_{r}']) for r in (1,2)]
attempts={(int(r['run']),int(r['event_index'])):r for r in csv.DictReader((old/'attempts.csv').open()) if r['policy']=='dpdrf_10pct'}
horizons={int(r['run']):float(r['observed_duration']) for r in csv.DictReader((old/'runs.csv').open()) if r['policy']=='dpdrf_10pct'}

def weight(d):
    return max(d[0]*ratio.denominator,d[1]*ratio.numerator)

def retained_target(users):
    totals=[sum((F(d[r],weight(d)) for d in users.values()),F(0)) for r in range(2)]
    return min(caps[r]/totals[r] for r in range(2) if totals[r])

def quantile(values,q):
    a=sorted(values)
    return a[max(0,math.ceil(q*len(a))-1)]

def stats(peaks,weights=None):
    if weights is None: weights=[1.]*len(peaks)
    total=sum(weights)
    mean=[sum(w*v[r] for v,w in zip(peaks,weights))/total for r in range(2)]
    sd=[math.sqrt(sum(w*(v[r]-mean[r])**2 for v,w in zip(peaks,weights))/total) for r in range(2)]
    def coverage(b):
        return sum(w for v,w in zip(peaks,weights) if all(v[r]<=b[r]+1e-12 for r in range(2)))/total
    def wquant(r,q):
        a=sorted((v[r],w) for v,w in zip(peaks,weights));acc=0.
        for value,w in a:
            acc+=w
            if acc>=q*total:return value
    candidates={}
    for n in (1,2):
        b=[mean[r]+n*sd[r] for r in range(2)]
        candidates[f'mean_plus_{n}_sd']={'reserve':b,'joint_coverage':coverage(b)}
    for q in (.95,.975,.99):
        b=[wquant(r,q) for r in range(2)]
        candidates[f'marginal_quantile_{q}']={'reserve':b,'joint_coverage':coverage(b)}
    for b in (.025,.05,.075,.1,.125,.15,.2):
        candidates[f'equal_reserve_{b}']={'reserve':[b,b],'joint_coverage':coverage([b,b])}
    return dict(samples=len(peaks),mean=mean,population_sd=sd,candidates=candidates)

flows={run:[] for run in horizons};intervals=[];last_run=None;zero_proposals=0;audited=0

def close_interval(t,ending,completed):
    intervals.append(dict(run=last_run,start=start,end=t,duration=t-start,ending=ending,
                          completed=completed,maximum_net_requirement=peak.copy(),
                          initial_residual=[1-v for v in reference]))

for row in csv.DictReader((old/'events.csv').open()):
    run=int(row['run']);t=float(row['time']);i=int(row['user_id']);kind=row['event_type']
    if run!=last_run:
        if last_run is not None:close_interval(horizons[last_run],'right_censored',False)
        last_run=run;users=dict(enumerate(initial));target=retained_target(users)
        previous=initial_used.copy();reference=previous.copy();start=0.;net=[0.,0.];peak=[0.,0.]
    d=(int(row['d_1']),int(row['d_2']))
    attempt=attempts.get((run,int(row['event_index'])))
    after=[float(row[f'dpdrf_10pct_utilization_{r}']) for r in (1,2)]
    before=[float(attempt[f'utilization_before_{r}']) for r in (1,2)] if attempt else after
    if kind=='departure':
        users.pop(i)
        delta=[before[r]-previous[r] for r in range(2)]
        assert max(delta)<=1e-10
    else:
        users[i]=d
        if attempt:
            w=weight(d);g=target.numerator//(target.denominator*w)
            zero_proposals+=int(g==0)
            delta=[g*d[r]/capfloat[r] for r in range(2)]
        else:
            delta=[after[r]-previous[r] for r in range(2)]
            assert min(delta)>=-1e-10
    for r in range(2):
        net[r]+=delta[r];peak[r]=max(peak[r],net[r])
    flows[run].append((t,delta, bool(attempt)))
    # All successful admissions/departures conserve the recorded interval flow.
    for r in range(2):
        terminal_request=delta[r] if attempt and kind=='arrival' else 0.
        assert math.isclose(reference[r]+net[r],before[r]+terminal_request,abs_tol=2e-10)
    audited+=1
    if attempt:
        assert attempt['success']=='1'
        close_interval(t,attempt['trigger'],True)
        start=t;reference=after.copy();net=[0.,0.];peak=[0.,0.]
        target=retained_target(users)
    previous=after
close_interval(horizons[last_run],'right_censored',False)
completed=[iv for iv in intervals if iv['completed']]
result=dict(scope='Existing event logs only. Includes the original retained-h request at an arrival-triggered reset, even though that request was not admitted unchanged.',
    events_audited=audited,zero_task_terminal_requests=zero_proposals,
    completed_intervals_duration_weighted=stats([iv['maximum_net_requirement'] for iv in completed],[iv['duration'] for iv in completed]),
    completed_intervals_equal_episode_weight=stats([iv['maximum_net_requirement'] for iv in completed]),
    censored_intervals=len(intervals)-len(completed),fixed_horizons={})
for width in (.05,.1,.25,.5,1.):
    peaks=[];reset_windows=0
    for run,events in flows.items():
        count=round(horizons[run]/width)
        nets=[[0.,0.] for _ in range(count)];maxima=[[0.,0.] for _ in range(count)];resets=[False]*count
        for t,delta,reset in events:
            j=min(int(t/width),count-1)
            for r in range(2):
                nets[j][r]+=delta[r];maxima[j][r]=max(maxima[j][r],nets[j][r])
            resets[j]|=reset
        peaks.extend(maxima);reset_windows+=sum(resets)
    result['fixed_horizons'][str(width)]=dict(duration_in_mean_session_units=width,
        expected_arrivals=200*width,windows_with_full_reset=reset_windows,**stats(peaks))
result['limitations']=[
    'Recomputation intervals end according to the existing buffer and trigger; their peaks are endogenous, not a distribution of unconstrained independent future fluctuations.',
    'Fixed windows are equal-duration descriptive windows of recorded request/release flows. They can cross full resets. Retained h and released allocations follow the original policy, so coverage is not a counterfactual guarantee for a new reserve policy.',
    'These are empirical quantiles, not Gaussian confidence bounds. Resource dependence is preserved when joint coverage is counted.',
    'A reserve must be linked to a desired absorption horizon/recomputation budget. A universal optimal buffer is not identified.',
    'This sizes extra residual headroom for net flows; it does not remove demand-mix slack. If a base allocation already leaves more than a proposed reserve, extension must consume some of that residual before the reserve becomes active.'
]
(Path(__file__).resolve().parents[3]/'experiments/pilots'/'buffer-estimation/results/buffer_estimate.json').write_text(json.dumps(result,indent=2)+'\n')
(Path(__file__).resolve().parents[3]/'experiments/pilots'/'buffer-estimation/results/buffer_interval_requirements.json').write_text(json.dumps(intervals,indent=2)+'\n')
print(json.dumps(dict(events=audited,zero_proposals=zero_proposals,
    interval_mean=result['completed_intervals_duration_weighted']['mean'],
    interval_sd=result['completed_intervals_duration_weighted']['population_sd'],
    horizons={k:{'mean':v['mean'],'sd':v['population_sd'],
        'q975':v['candidates']['marginal_quantile_0.975'],
        'five_percent':v['candidates']['equal_reserve_0.05']['joint_coverage'],
        'resets':v['windows_with_full_reset']} for k,v in result['fixed_horizons'].items()}),indent=2))
