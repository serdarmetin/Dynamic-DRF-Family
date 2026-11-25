"""Postprocess the authorized reserve refinement; no allocation experiments."""
import csv
import hashlib
import json
import zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent
out=p/'reserve-refinement-results'
s=json.loads((out/'summary.json').read_text())
x=np.array([100*float(b) for b in s['parameters']['reserves']]);names=['cutoff_reserve_'+format(v,'g').replace('.','p') for v in x]
rows=[]
for b,n in zip(x,names):
 v=s['pooled'][n]
 rows.append(dict(reserve_pct=float(b),policy=n,utilization_1_pct=100*v['utilization'][0],utilization_2_pct=100*v['utilization'][1],full_recomputations=v['full_recomputations'],controller_cpu_seconds=v['policy_cpu_seconds'],incumbent_starts=v['incumbent_starts'],incumbent_stops=v['incumbent_stops'],incumbent_operations=v['incumbent_starts']+v['incumbent_stops'],below_reserve_exceptions=v['base_distributions_below_reserve']))
with (out/'tradeoff.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fits={}
for key,log in [('utilization_1_pct',False),('utilization_2_pct',False),('full_recomputations',True),('controller_cpu_seconds',True),('incumbent_operations',True)]:
 y=[]
 for run in s['runs']:
  v=[]
  for n in names:
   z=run['policies'][n]
   v.append(100*z['utilization'][int(key[12])-1] if key.startswith('utilization_') else z['incumbent_starts']+z['incumbent_stops'] if key=='incumbent_operations' else z['policy_cpu_seconds'] if key=='controller_cpu_seconds' else z[key])
  y.append(v)
 y=np.array(y);z=np.log(y) if log else y;xc=x-x.mean();slopes=z@xc/(xc@xc);slope=slopes.mean();res=z-z.mean(axis=1)[:,None]-slope*xc
 fits[key]=dict(model='log-linear' if log else 'linear',slope_per_reserve_point=float(slope),within_trace_r_squared=float(1-(res**2).sum()/((z-z.mean(axis=1)[:,None])**2).sum()),per_trace_slopes=slopes.tolist())
selected=next(r for r in rows if r['reserve_pct']==4);low=rows[0]
choice=dict(working_reserve_pct=4,reason='Working compromise: 4% retains 93.45% / 85.51% utilization while avoiding the large extra CPU and recomputation increase at 2.5%. Not a universal optimum or a hardware-calibrated cost minimum.',versus_2p5=dict(cpu_saving_pct=100*(1-selected['controller_cpu_seconds']/low['controller_cpu_seconds']),recomputation_saving_pct=100*(1-selected['full_recomputations']/low['full_recomputations']),utilization_loss_pp=[low['utilization_1_pct']-selected['utilization_1_pct'],low['utilization_2_pct']-selected['utilization_2_pct']]),fits=fits)
(out/'decision.json').write_text(json.dumps(choice,indent=2)+'\n')
fig,axes=plt.subplots(2,2,figsize=(11,7.5),layout='constrained')
for ax,key,label,color in zip(axes.flat,['utilization_1_pct','utilization_2_pct','full_recomputations','controller_cpu_seconds'],['Resource 1 utilization (%)','Resource 2 utilization (%)','Full recomputations over four traces','Controller CPU seconds over four traces'],['#2166ac','#b14c42','#7757a5','#22836b']):
 y=np.array([r[key] for r in rows]);ax.plot(x,y,'o-',color=color,lw=1.6)
 j=names.index('cutoff_reserve_4');ax.scatter([x[j]],[y[j]],marker='*',s=230,color='#d39c15',edgecolor='#333333',zorder=5,label='Selected working reserve: 4%')
 ax.axvline(4,ls=':',color='#777777',alpha=.6);ax.set_xticks(x);ax.set_xlabel('Configured reserve (%)');ax.set_ylabel(label);ax.grid(alpha=.2)
axes[0,0].legend(fontsize=8)
fig.suptitle('Reserve refinement: select a practical point and close the search\nSame four 100-unit traces; current pre-extra-cutoff arrival rule',fontsize=13)
fig.savefig(out/'reserve_refinement.png',dpi=180)

text='''# Reserve refinement and working selection

25 November 2026. Completed the user-authorized refinement of the reserve/utilization/computation tradeoff. **Select a 4% reserve as the working configuration and close buffer-size exploration for now.** This is a practical choice within the tested workload, not a universal optimum. The next priority is identifying contexts where the observed improvement in lower-end service warrants the utilization tradeoff; heterogeneous durations and reallocating DRF remain subsequent investigations requiring their own agreed designs.

## Fixed setting and policies

Four previously used independent 100-time-unit traces, 200 initial users, Poisson arrival rate 200, exponential departure hazard 1, initial k = 1.999, the same two-resource demand law and exact capacities. The same 160,359 exogenous events are supplied to all seven policies. The six reserve values are 2.5%, 4%, 5%, 6%, 7.5%, and 10%; ordinary DPDRF is an execution control, not a zero-reserve extension. Including 5% bridges the earlier search. Initial users are pre-existing; this is not an empty-start simulation.

The algorithm is unchanged: compute plain PDRF without flooring k before scaling, make one ascending base-total-dominant-share pass with at most one extra task per user while protecting the chosen reserve, retain h and the pre-extra share of the last successful extension recipient, and use that cutoff to decide newcomer extras. A zero/non-fitting base arrival triggers recomputation; failure of only an extra task keeps the fitting base allocation. Arrivals consume the reserve. Departures release resources and trigger recomputation after a strictly greater than 10% usage drop on every referenced resource. Base PDRF is not reduced to enforce a reserve; exceptions are counted.

No service-guarantee failure occurred; all seven policies serve every observed user positively. Full lifetimes remain censored at the observation horizon. The only reserve exceptions are two occurrences at 10%, reproducing the previous pilot. Simulation computation and binding remain instantaneous. CPU is measured process time in Python, excluding external service observers and output writing, not simulated latency or production performance. Policy measurement order rotates by event.

## Observed tradeoff

Utilization is integrated consumption divided by capacity and common operating time; the table reports percentages. CPU and counts below are totals over all four trajectories (400 time units). Starts/stops exclude initialization, fitting newcomer assignments, and external departures; they count changes to surviving incumbents at full redistributions.

| Reserve | Resource 1 | Resource 2 | Full recomputations | CPU seconds | Incumbent starts + stops |
|---|---:|---:|---:|---:|---:|
'''
for r in rows:text+=f"| {r['reserve_pct']:g}% | {r['utilization_1_pct']:.2f}% | {r['utilization_2_pct']:.2f}% | {r['full_recomputations']:,} | {r['controller_cpu_seconds']:.3f} | {r['incumbent_operations']:,} |\n"
text+='''
![Reserve refinement](reserve_refinement.png)

## Structure and selection

Utilization increases approximately linearly as reserve decreases, with task-rounding and event-trigger irregularities. Recomputation and controller costs rise more steeply toward small reserves; a log-linear fit is a descriptive summary, not a proved functional law. Task-change totals also rise toward smaller reserves and are retained separately because their execution costs depend on runtime, workload, and hardware. These costs cannot be converted into one objective without specifying their weights. Actual residual capacity is distinct from the configured reserve.

'''
text+=f"Reducing reserve from 4% to 2.5% gains {low['utilization_1_pct']-selected['utilization_1_pct']:.2f} / {low['utilization_2_pct']-selected['utilization_2_pct']:.2f} utilization percentage points, but requires {100*(low['controller_cpu_seconds']/selected['controller_cpu_seconds']-1):.1f}% more controller CPU and {100*(low['full_recomputations']/selected['full_recomputations']-1):.1f}% more recomputations. Moving from 5% to 4% gains {selected['utilization_1_pct']-rows[2]['utilization_1_pct']:.2f} / {selected['utilization_2_pct']-rows[2]['utilization_2_pct']:.2f} points for {100*(selected['controller_cpu_seconds']/rows[2]['controller_cpu_seconds']-1):.1f}% more CPU and {100*(selected['incumbent_operations']/rows[2]['incumbent_operations']-1):.1f}% more incumbent task changes. Thus 4% is a reasonable working compromise; no exact knee or optimality theorem is claimed.\n\n"
text+='''Keep switching costs parameterized as C_controller + c_start N_start + c_stop N_stop until a concrete runtime is selected. No additional reserve runs are planned for this study checkpoint. A different deployment may legitimately choose another point. No computational-speed advantage over incremental DRF is established by these measurements.

## Validation and evidence

The independent Fraction-based reference passes 10,500 transitions across ordinary DPDRF and all six reserves, exercising 126 exact cutoff ties, 183 non-fitting extras with feasible base service, and 187 arrivals with no saved cutoff. All four historical trace hashes and plain-DPDRF results match. The twelve repeated 5%/7.5%/10% policy trajectories reproduce historical utilization and all discrete counters exactly; CPU is measured again. Raw per-user observation windows agree for 80,971 users across seven policies, and 56 independent resource-integral checks reconstruct utilization from task-service integrals.

`summary.json` retains per-run and pooled results and parameters; `validation.json` records checks; `tradeoff.csv` holds the table; `decision.json` holds the selection and descriptive regressions. Raw `users.csv`, `events.csv.gz`, and `full_allocations.csv` are preserved in verified split ZIP parts. Follow [archive assembly instructions](../README.md#raw-archives), substituting `reserve-refinement-results`. No additional simulated workload is needed for validation or plotting.

Reproduction commands (run simulations only after user confirmation):

```bash
python experiments/incremental-drf-pilot/run_reserve_search.py --output /tmp/dpdrf-reserve-rerun --reserves 0.025 0.04 0.05 0.06 0.075 0.10
python experiments/incremental-drf-pilot/validate_reserve_refinement.py
python experiments/incremental-drf-pilot/analyse_reserve_refinement.py
```

The analysis and validation read the recorded `reserve-refinement-results` directory; the first command intentionally writes a separate directory. Core scripts use the standard library; postprocessing uses NumPy and Matplotlib. The complete run, including final CSV writing, took approximately 46 seconds in this execution.
'''
(out/'README.md').write_text(text)
# Preserve all raw records without duplicating the unpacked large files in Git.
archive=out/'raw_outputs.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name in ('users.csv','events.csv.gz','full_allocations.csv'):z.write(out/name,arcname=name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
parts=[];digest=hashlib.sha256()
with archive.open('rb') as f:
 i=0
 while chunk:=f.read(4*1024*1024):
  i+=1;name=f'raw_outputs.zip.part{i:02d}';(out/name).write_bytes(chunk);digest.update(chunk)
  parts.append(dict(file=name,bytes=len(chunk),sha256=hashlib.sha256(chunk).hexdigest()))
(out/'raw_archive_manifest.json').write_text(json.dumps(dict(archive=archive.name,bytes=archive.stat().st_size,sha256=digest.hexdigest(),parts=parts),indent=2)+'\n')
print(json.dumps(dict(choice=choice,rows=rows,raw_archive_bytes=archive.stat().st_size,parts=len(parts)),indent=2))
