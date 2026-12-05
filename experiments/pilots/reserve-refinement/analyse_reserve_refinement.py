"""Regress and plot recorded reserve results; no new workload or archive writes."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent
out=Path(__file__).resolve().parents[3]/'experiments/pilots'/'reserve-refinement'
s=json.loads((out/'summary.json').read_text())
x=np.array([100*float(b) for b in s['parameters']['reserves']])
names=['cutoff_reserve_'+format(b,'g').replace('.','p') for b in x]
full={}
with (out/'full_allocations.csv').open() as f:
 for row in csv.DictReader(f):
  assert int(row['success'])==1
  full.setdefault((int(row['run']),row['policy']),[]).append(row)
refs={}
for run in s['runs']:
 for name in names:
  logs=sorted(full[(run['run'],name)],key=lambda z:float(z['time']))
  assert float(logs[0]['time'])==0
  area=np.zeros(2);duration=0.
  for j,row in enumerate(logs):
   dt=(float(logs[j+1]['time']) if j+1<len(logs) else run['horizon'])-float(row['time'])
   assert dt>=0
   area+=dt*np.array([1-float(row['residual_1']),1-float(row['residual_2'])]);duration+=dt
  assert abs(duration-run['horizon'])<1e-9
  refs[(run['run'],name)]=100*area/duration

metrics={
 'utilization_1_pct':('Resource 1 rolling utilization (%)',False,False,lambda v,ref:100*v['utilization'][0]),
 'utilization_2_pct':('Resource 2 rolling utilization (%)',False,False,lambda v,ref:100*v['utilization'][1]),
 'reference_1_pct':('Resource 1 post-recomputation reference (%)',False,False,lambda v,ref:ref[0]),
 'reference_2_pct':('Resource 2 post-recomputation reference (%)',False,False,lambda v,ref:ref[1]),
 'full_recomputations':('Full recomputations',True,True,lambda v,ref:v['full_recomputations']),
 'controller_cpu_seconds':('Controller CPU seconds',True,True,lambda v,ref:v['policy_cpu_seconds']),
 'incumbent_starts':('Incumbent task starts',True,True,lambda v,ref:v['incumbent_starts']),
 'incumbent_stops':('Incumbent task stops',True,True,lambda v,ref:v['incumbent_stops'])}
fits={};arrays={};xx=np.linspace(x.min(),x.max(),250);xc=x-x.mean()
for key,(label,log,total,fn) in metrics.items():
 y=np.array([[fn(run['policies'][name],refs[(run['run'],name)]) for name in names] for run in s['runs']])
 arrays[key]=y;z=np.log(y) if log else y;intercepts=z.mean(axis=1);slopes=z@xc/(xc@xc);slope=float(slopes.mean());fitted=intercepts[:,None]+slope*xc
 design=np.column_stack((np.repeat(np.eye(len(s['runs'])),len(x),axis=0),np.tile(xc,len(s['runs']))))
 assert abs(np.linalg.lstsq(design,z.ravel(),rcond=None)[0][-1]-slope)<1e-11
 fit=dict(label=label,response='log' if log else 'linear',slope_per_reserve_point=slope,run_intercepts_at_mean_reserve=intercepts.tolist(),within_trace_r_squared=float(1-((z-fitted)**2).sum()/((z-z.mean(axis=1)[:,None])**2).sum()),per_trace_slopes=slopes.tolist())
 if log:fit['relative_response_change_pct_per_reserve_point']=float(100*np.expm1(slope))
 fits[key]=fit

rows=[]
for j,(b,name) in enumerate(zip(x,names)):
 v=s['pooled'][name];ref=np.mean([refs[(run['run'],name)] for run in s['runs']],axis=0)
 rows.append(dict(reserve_pct=float(b),policy=name,reference_1_pct=float(ref[0]),reference_2_pct=float(ref[1]),utilization_1_pct=100*v['utilization'][0],utilization_2_pct=100*v['utilization'][1],net_dynamic_1_pp=100*v['utilization'][0]-ref[0],net_dynamic_2_pp=100*v['utilization'][1]-ref[1],full_recomputations=v['full_recomputations'],controller_cpu_seconds=v['policy_cpu_seconds'],incumbent_starts=v['incumbent_starts'],incumbent_stops=v['incumbent_stops'],incumbent_operations=v['incumbent_starts']+v['incumbent_stops'],below_reserve_exceptions=v['base_distributions_below_reserve']))
with (out/'tradeoff.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report=dict(selection_status='7.5% fixed for remaining experiments; deployment reserve remains use-case dependent',experimental_reserve_pct=7.5,experimental_reserve_agreed_date='2026-11-25',cost_components=['controller process CPU seconds','incumbent task starts','incumbent task stops'],method='Fixed trace intercept OLS; utilization linear, each cost response log-linear. Six configured reserves, four independent traces; 24 observations are not 24 independent workloads.',reference_method='Hold actual post-full utilization through its subsequent interval, including the final censored interval, then duration-weight over operating time. Rolling minus reference is net event-driven change, not gross buffer usage or a causal counterfactual.',scope='Descriptive fits over 2.5%-10% at one demand/capacity law; no extrapolation or production cost inference. The ordinary control and historical nearest-arrival variants are excluded from reserve regression.',source_summary_sha256=hashlib.sha256((out/'summary.json').read_bytes()).hexdigest(),fits=fits)
(out/'decision.json').write_text(json.dumps(report,indent=2)+'\n')

def prediction(key):
 fit=fits[key];v=np.array(fit['run_intercepts_at_mean_reserve'])[:,None]+fit['slope_per_reserve_point']*(xx-x.mean())
 if fit['response']=='log':v=np.exp(v)
 return v.sum(axis=0) if metrics[key][2] else v.mean(axis=0)

fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
for r,ax in enumerate(axes,1):
 for key,label,color,marker,style in [(f'reference_{r}_pct','Post-full reference','#3a79a5','o','--'),(f'utilization_{r}_pct','Rolling utilization','#a64779','s','-')]:
  ax.scatter(x,arrays[key].mean(axis=0),color=color,marker=marker,s=34,zorder=4,label=label+' (observed)')
  ax.plot(xx,prediction(key),color=color,ls=style,lw=1.6,label=label+' (linear fit)')
 ax.set_title(f'Resource {r}');ax.set_ylabel('Utilization (%)');ax.set_xlabel('Configured reserve (%)');ax.set_xticks(x);ax.grid(alpha=.2)
axes[0].legend(fontsize=8)
fig.suptitle('Reserve versus utilization: allocation level and subsequent dynamics\nFour matched traces; post-full references weighted by following interval duration',fontsize=12)
fig.savefig(out/'reserve_refinement.png',dpi=170)

fig,axes=plt.subplots(2,2,figsize=(10.5,7.2),layout='constrained')
for ax,key,color in zip(axes.flat,['full_recomputations','controller_cpu_seconds','incumbent_starts','incumbent_stops'],['#735da7','#25846f','#3876ab','#b26443']):
 y=arrays[key].sum(axis=0);ax.scatter(x,y,color=color,s=38,label='Observed total',zorder=4)
 ax.plot(xx,prediction(key),color=color,lw=1.6,label='Log-linear regression')
 ax.set_ylabel(metrics[key][0]);ax.set_xlabel('Configured reserve (%)');ax.set_xticks(x);ax.grid(alpha=.2)
 f=fits[key];ax.set_title(f'Per +1 reserve point: {f["relative_response_change_pct_per_reserve_point"]:+.1f}% relative',fontsize=10)
 if key=='incumbent_starts' or key=='incumbent_stops':ax.ticklabel_format(axis='y',style='plain')
axes[0,0].legend(fontsize=8)
fig.suptitle('Separate cost components: no assumed exchange rate\nTotals over four 100-unit traces; CPU is Python process-time diagnostics',fontsize=12)
fig.savefig(out/'reserve_cost_components.png',dpi=170)

text='''# Reserve tradeoff: regressions and deployment-dependent choice

25 November 2026. The authorized six-level reserve study is complete. **Present reserve as a parameter to choose according to the use case; no universal value is selected.** The previously suggested 4% is an illustrative compromise, not an agreed deployment default. Further buffer optimization is paused. **Use 7.5% reserve for remaining experiments**, as agreed on 25 November 2026; deployment reserve remains use-case dependent. The immediate priority is identifying contexts where stronger lower-end service warrants the utilization and allocation-change tradeoffs.

## Fixed setting

Four previously used independent 100-time-unit traces, 200 initial users, Poisson arrival rate 200, exponential departure hazard 1, initial k = 1.999, unchanged two-resource demand law and exact capacities. The same 160,359 external events feed all seven policies. Six reserves: 2.5%, 4%, 5%, 6%, 7.5%, 10%; ordinary DPDRF is an execution control, not a zero-reserve extension. Newcomers are not restricted below the current maximum dominant share.

The algorithm retains base PDRF without flooring k first, one ascending base allocated-dominant-share extension pass, and the pre-extra share of the last successful extra-task recipient as the arrival cutoff. Base-zero/non-fitting arrivals trigger recomputation; a non-fitting extra alone keeps the feasible base allocation. Arrivals can consume the reserve. The 10% departure trigger is unchanged. Reserve restrictions apply to extension extras; base allocations are not reduced to enforce them.

All policies complete the common observation horizon and serve every observed user positively. Lifetimes remain censored. Only the 10% reserve has base-allocation reserve exceptions (two). Controller and binding delays remain instantaneous in simulated time. CPU measurements exclude external service observers and file output; policy measurement order rotates by event. No computational-speed advantage over incremental DRF is established.

## Utilization regression and dynamic decomposition

For each matched trace, fit a separate intercept and a common reserve slope. Utilization uses a linear response; each cost component below uses a log response. There are six reserve levels and four independent traces, not 24 independent workloads. The fits are descriptive within the tested 2.5%-10% range, rather than established functional laws or predictions for other demand/capacity regimes.

![Observed utilization and linear regressions](reserve_refinement.png)

The post-full reference is actual utilization immediately after each successful full distribution, weighted by the duration of its subsequent interval, including the final censored interval. Rolling utilization is duration-weighted over the same operating horizon. Their difference separates the retained allocation reference from net subsequent arrival/departure dynamics. It is not a count of gross buffer usage or a causal comparison under fixed intervals.

Each paired entry is resource 1 / resource 2. Utilization entries are percentages; changes are percentage points.

| Reserve | Post-full reference | Rolling utilization | Net dynamic change |
|---|---:|---:|---:|
'''
for r in rows:text+=f"| {r['reserve_pct']:g}% | {r['reference_1_pct']:.2f} / {r['reference_2_pct']:.2f} | {r['utilization_1_pct']:.2f} / {r['utilization_2_pct']:.2f} | {r['net_dynamic_1_pp']:+.2f} / {r['net_dynamic_2_pp']:+.2f} |\n"
text+='''
Smaller reserves allow higher immediate allocation but show larger net losses on resource 1 before the next distribution. The 10% configuration has positive net change on both resources. Negative net change does not mean the buffer is unused; arrivals and departures can both be substantial while net usage falls. Resource-mix slack makes realized residuals differ from configured reserves.

## Computation and allocation changes

![Observed cost components and log-linear regressions](reserve_cost_components.png)

The panels and table deliberately keep controller CPU, task starts, and task stops separate. CPU/process overhead and memory/runtime operations have different bottlenecks and scaling, and cannot be added without a deployment-specific conversion. The coefficient for starting a task may also differ from stopping one and may depend on its memory footprint, lost progress, runtime, and hardware.

CPU and counts are totals over all four traces. Incumbent starts/stops exclude initialization, fitting newcomers, and external departures; they count task-unit changes during full redistributions.

| Reserve | Full recomputations | Controller CPU seconds | Incumbent starts | Incumbent stops |
|---|---:|---:|---:|---:|
'''
for r in rows:text+=f"| {r['reserve_pct']:g}% | {r['full_recomputations']:,} | {r['controller_cpu_seconds']:.3f} | {r['incumbent_starts']:,} | {r['incumbent_stops']:,} |\n"
text+='''
Use the measured cost vector C(b) = (T_CPU(b), N_start(b), N_stop(b)), alongside utilization, rather than asserting that one cost dominates another. A use case may introduce coefficients to express components in a common unit (for example monetary cost); only then is a weighted sum interpretable. Process CPU time must not be silently added to wall-clock switching latency. Per-task costs can be replaced by heterogeneous costs when a concrete workload is selected. Contention and overlap may require a richer implementation model.

## Regression summary

Slopes use reserve in percentage points (for example 4% to 5% is +1). Relative cost changes refer to the fitted log response. R-squared removes trace-specific intercepts and is calculated in the response space used for fitting. CPU is a single execution per workload, not a replicated production benchmark.

| Response | Change per +1 reserve point | Within-trace R-squared |
|---|---:|---:|
'''
for key in ('utilization_1_pct','utilization_2_pct','full_recomputations','controller_cpu_seconds','incumbent_starts','incumbent_stops'):
 f=fits[key];effect=f['relative_response_change_pct_per_reserve_point'] if f['response']=='log' else f['slope_per_reserve_point'];unit='% relative' if f['response']=='log' else 'pp'
 text+=f"| {f['label']} | {effect:+.2f} {unit} | {f['within_trace_r_squared']:.3f} |\n"
text+='''
## Validation and retained evidence

The independent Fraction reference passes 10,500 transitions, including 126 exact cutoff ties, 183 infeasible extras with fitting base service, and 187 arrivals without a cutoff. All four trace hashes and plain-DPDRF results match the historical control. Twelve repeated 5%/7.5%/10% trajectories reproduce utilization and discrete counters; CPU is measured again. Observation windows match for 80,971 users across seven policies. Fifty-six independent resource-integral checks reconstruct utilization from task-service integrals.

`summary.json` contains original per-run/pooled measurements; `validation.json` contains the checks. `tradeoff.csv` adds the dynamic decomposition; `decision.json` records the deployment-dependent interpretation and regression coefficients. The postprocessing script verifies its regression slope against an explicit trace-intercept least-squares design. No new workload was generated to create the plots or decomposition.

Raw users, events, and full-allocation logs are retained in verified split ZIP archives. Follow [assembly instructions](../../../obsoloted-trajectories/incremental-drf/README.md#raw-archives), using `--results experiments/pilots/reserve-refinement`. Postprocessing does not rewrite raw archives. Reproduction commands:

```bash
# Starting another workload simulation requires user confirmation.
python experiments/pilots/reserve-search/run_reserve_search.py --output /tmp/dpdrf-reserve-rerun --reserves 0.025 0.04 0.05 0.06 0.075 0.10
# Existing-data checks and plots:
python experiments/pilots/reserve-refinement/validate_reserve_refinement.py
python experiments/pilots/reserve-refinement/analyse_reserve_refinement.py
```

Analysis and validation read the retained `experiments/pilots/reserve-refinement` directory. Core scripts use the standard library; plotting uses NumPy and Matplotlib. The recorded workload run, including final CSV writing, took approximately 46 seconds. The next stage is use-case selection, rather than continued reserve optimization.
'''
(out/'README.md').write_text(text)
print(json.dumps(dict(status='postprocessing complete',selection=report['selection_status'],regressions=fits),indent=2))
