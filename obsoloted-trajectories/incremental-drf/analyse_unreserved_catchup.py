#!/usr/bin/env python3
"""Summarize existing catch-up records and saved comparators; no simulation."""
import csv
import gzip
import hashlib
import html
import json
import math
import statistics
import zipfile
from collections import defaultdict
from pathlib import Path

# Locate shared reference code and historical helpers from any working directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'obsoloted-trajectories/incremental-drf'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from run_sweep_batch import quantiles, write_json


def main():
    here=Path(__file__).resolve().parent
    root=here/'unreserved-catchup-results'
    source=here/'sweep-batch-01'
    new=json.loads((root/'summary.json').read_text())['results']
    policies=['dpdrf','unreserved_dpdrf','reset_drf','nonreset_drf']
    names=['DPDRF, 7.5% reserve','DPDRF, no reserve','Resetting DRF','Non-resetting DRF']
    colors=['#bd3d71','#25974c','#1765ad','#d18414']
    results=defaultdict(list)
    users=defaultdict(list)
    full=defaultdict(list)
    for cap in (1,4):
        for rep in (0,1):
            case=f's0.15-c{cap}-r{rep}'
            old=json.loads((source/case/'summary.json').read_text())['results']
            for r in old+[x for x in new if x['capacity_multiplier']==cap and x['replicate']==rep]:
                results[cap,r['timing'],r['policy']].append(r)
            for parent in (source,root):
                with gzip.open(parent/case/'users.csv.gz','rt') as f:
                    for r in csv.DictReader(f):
                        if int(r['completed']):
                            r.update(replicate=rep)
                            users[cap,r['timing'],r['policy']].append(r)
                with gzip.open(parent/case/'full_allocations.json.gz','rt') as f:
                    for r in json.load(f):
                        full[cap,r['timing'],r['policy'],rep].append(r)
    for cap in (1,4):
        for timing in ('zero','one_second','one_minute'):
            cohorts=[{(r['replicate'],r['user_id']) for r in users[cap,timing,p]} for p in policies]
            assert all(c==cohorts[0] for c in cohorts)
    table=[]
    for cap in (1,4):
        for timing in ('zero','one_second','one_minute'):
            seconds=60 if timing=='one_minute' else 1
            for policy,name in zip(policies,names):
                rr=results[cap,timing,policy]
                rows=users[cap,timing,policy]
                waits=[float(r['waiting_to_first']) for r in rows if r['waiting_to_first']!='']
                entry=dict(capacity_multiplier=cap,timing=timing,policy=policy,
                           utilization_1=statistics.mean(r['utilization_percent'][0] for r in rr),
                           utilization_2=statistics.mean(r['utilization_percent'][1] for r in rr),
                           mean_recomputations=statistics.mean(r['full_attempts'] for r in rr),
                           controller_busy_percent=statistics.mean(r['controller_busy_percent'] for r in rr),
                           mean_starts=statistics.mean(r['starts_excluding_initial'] for r in rr),
                           mean_stops=statistics.mean(r['scheduler_stops'] for r in rr),
                           mean_initial_starts=statistics.mean(r['initial_starts'] for r in rr),
                           mean_wait_ms=1000*seconds*statistics.mean(waits),
                           p95_wait_ms=1000*seconds*quantiles(waits)['p95'],
                           p99_wait_ms=1000*seconds*quantiles(waits)['p99'],
                           unserved=sum(int(r['never_served']) for r in rows),
                           completed=len(rows),
                           J_p05=quantiles([float(r['integrated_share']) for r in rows])['p05'])
                # Time-weight each actual post-full residual over the following
                # interval, excluding startup before the first completion.
                for resource in range(2):
                    area=duration=0.
                    for rep in (0,1):
                        fs=full[cap,timing,policy,rep]
                        for i,row in enumerate(fs):
                            stop=fs[i+1]['time'] if i+1<len(fs) else 10.
                            dt=stop-row['time']
                            assert dt>=0
                            area+=dt*row['residual_percent'][resource]
                            duration+=dt
                    entry[f'post_full_residual_{resource+1}']=area/duration if duration else None
                table.append(entry)
    with (root/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    for timing in ('one_second','one_minute'):
        seconds=60 if timing=='one_minute' else 1
        for metric in ('average','accumulated'):
            fig,axes=plt.subplots(2,4,figsize=(15,8),sharex=True,sharey=True,layout='constrained')
            maximum=max(100*float(r['average_share'] if metric=='average' else r['integrated_share'])*
                        (1 if metric=='average' else seconds)
                        for cap in (1,4) for p in policies for r in users[cap,timing,p])
            xmax=max(100*float(r['ds']) for cap in (1,4) for p in policies for r in users[cap,timing,p])
            for ri,cap in enumerate((1,4)):
                for ci,(p,name,color) in enumerate(zip(policies,names,colors)):
                    ax=axes[ri,ci];rows=users[cap,timing,p]
                    x=np.array([100*float(r['ds']) for r in rows])
                    y=np.array([100*float(r['average_share'] if metric=='average' else r['integrated_share'])*
                                (1 if metric=='average' else seconds) for r in rows])
                    ax.scatter(x,y,s=3,alpha=.18,color=color,linewidths=0,rasterized=True)
                    if metric=='average':ax.plot([0,xmax],[0,xmax],'--',color='#333333',lw=.8)
                    ax.set_yscale('symlog',linthresh=1)
                    ax.set_ylim(-.025,max(1,maximum)*1.1);ax.set_xlim(0,xmax*1.025)
                    ax.grid(alpha=.2)
                    ax.set_title(f'{name}\n{len(rows):,} users; {sum(y==0):,} zero service',fontsize=9)
                    if ci==0:ax.set_ylabel(f'Capacity ×{cap}')
            fig.supxlabel('Per-task dominant share (%)')
            fig.supylabel('Session-average dominant share (%)' if metric=='average' else
                          'Accumulated dominant-share service (%·seconds)')
            fig.suptitle(f'{seconds}-second mean session; reference demand spread 0.15\n'
                         'Matched completed users; two repetitions pooled; common axes; zero service included\n'
                         'Y-axis linear to 1, logarithmic above'+
                         ('; dashed line: one task throughout session' if metric=='average' else ''),fontsize=11)
            fig.savefig(root/f'{metric}-{timing}.png',dpi=150);plt.close(fig)
    report='''# Unreserved extended DPDRF: matched catch-up

27 November 2026. Authorized small follow-up, using the **current cutoff arrival rule** with zero extension reserve. The comparison includes reserved DPDRF, unreserved DPDRF, resetting DRF and non-resetting DRF. No-reserve means no protected residual target; rounding and the one-pass limit can still leave capacity unused.

## Matched design

Reuse the first sweep's middle reference demand spread (0.15), capacity multipliers 1 and 4, both independent repetitions, all initial demands, exact capacities and arrival/departure traces. Each trajectory has 200 initial users, Poisson arrivals at 200 per normalized unit, exponential mean session one unit, and a 10-unit horizon. Baseline initial k is 1.5 (6 at 4× capacity). Zero-cost, one-second and one-minute time mappings give 12 new policy trials. The three existing comparator policies and their numerical results are reused.

Only the extension reserve changes to zero. Keep base PDRF, one ascending base-share extension pass, at most one extra task per user, pre-extra cutoff arrivals, net incumbent changes and the 10% departure-drop trigger. The default 7.5% parameterization is replayed in all 12 conditions and checked exactly against saved metrics. The zero-cost unreserved policy is independently checked against the existing Policy engine in all four workloads.

The saved CPU calibration anchors the clock. Paired full-kernel microbenchmarks (30 post-warmup measurements per variant at populations 100/200/400, alternating order) estimate unreserved/reserved cost ratios; apply those ratios only to the saved full-DPDRF cost. Dispatch and DRF costs remain unchanged. This accounts for the extension's changed number of grants without replacing historical timings with measurements from a later machine session. These are prototype timing assumptions, not production benchmarks; raw calibration samples and adjustment ratios are retained.

## Comparison

Utilization uses total physical capacity as denominator and integrates the full observation window, including computation. Rows below average two equal-length repetitions. Full recomputations exclude initialization. Mean waiting is absolute time, includes zero waits among served completed users, and reports unserved departures separately. Starts include direct admissions and post-initial scheduler additions; stops exclude external departures.

'''
    for timing in ('one_second','one_minute'):
        label='One-second' if timing=='one_second' else 'One-minute'
        report+=f'### {label} mean sessions\n\n'
        report+='| Capacity | Policy | Utilization R1 / R2 | Full recomputations | Controller busy | Starts / stops | Mean wait (ms) | Unserved |\n|---|---|---:|---:|---:|---:|---:|---:|\n'
        for cap in (1,4):
            for policy,name in zip(policies,names):
                r=next(x for x in table if x['capacity_multiplier']==cap and x['timing']==timing and x['policy']==policy)
                report+=f"| ×{cap} | {name} | {r['utilization_1']:.2f}% / {r['utilization_2']:.2f}% | {r['mean_recomputations']:.1f} | {r['controller_busy_percent']:.3f}% | {r['mean_starts']:.0f} / {r['mean_stops']:.0f} | {r['mean_wait_ms']:.4f} | {r['unserved']} / {r['completed']} |\n"
        report+=f'\n![Session-average service]({"average-"+timing+".png"})\n\n![Accumulated service]({"accumulated-"+timing+".png"})\n\n'
    report+='''## Interpretation

Removing the reserve raises utilization by about 2.9–4.6 percentage points per resource in these finite-time conditions, with roughly 16–23 times as many full attempts as reserved DPDRF. Modeled controller occupancy rises from about 0.2% to 3.0–3.2% at the one-second mapping. Scheduler-induced stops also rise, but remain far below the release-all comparator's counts.

At the one-second mapping, unreserved DPDRF exceeds resetting DRF's mean utilization at both tested capacities, while using substantially less controller time and fewer task changes. At the one-minute mapping, resetting DRF retains a utilization advantage. Unreserved DPDRF therefore provides a useful fourth comparator: the zero-reserve allocation method has a benefit distinct from the additional computation savings obtained by protecting a buffer. This does not require removing incidental rounding and demand-mix residuals.

The service plots retain tight session-average distributions for both DPDRF variants; the fifth-percentile accumulated service is modestly higher without the reserve in these pooled cases. This is descriptive, not a proof of equal fairness or universal improvement. Mean admission waiting rises when the reserve is removed and does not uniformly beat resetting DRF at every setting. No further reserve value was optimized or selected.

## Buffer accounting and service

The next table separates the residual immediately after full allocations (held as a duration-weighted reference until the next completion, excluding startup before the first completion) from the actual rolling residual. Their difference describes net subsequent depletion or accumulation, not a causal decomposition of every resource release. Unreserved residual includes demand-mix slack and final integer rounding. Neither reserve setting permanently removes capacity from admission.

Fifth-percentile accumulated service gives each completed user equal weight, including zero service. J below uses normalized mean-session time units (multiply by 1 or 60 for seconds); it is distinct from session-average share and resource utilization.

| Timescale | Capacity | DPDRF reserve | Post-full residual R1 / R2 | Rolling residual R1 / R2 | J fifth percentile (%)·time unit |
|---|---|---|---:|---:|---:|
'''
    for timing in ('one_second','one_minute'):
        for cap in (1,4):
            for policy,reserve in [('dpdrf','7.5%'),('unreserved_dpdrf','0%')]:
                r=next(x for x in table if x['capacity_multiplier']==cap and x['timing']==timing and x['policy']==policy)
                report+=f"| {timing} | ×{cap} | {reserve} | {r['post_full_residual_1']:.2f}% / {r['post_full_residual_2']:.2f}% | {100-r['utilization_1']:.2f}% / {100-r['utilization_2']:.2f}% | {100*r['J_p05']:.5f} |\n"
    report+='''
## Scope, validation and reproduction

This is a two-capacity, single-demand-spread catch-up, not a full new sweep or a duration-heterogeneity experiment. Two workload repetitions support descriptive comparisons, not final uncertainty claims. All four policies use exactly the same completed-user cohorts in every condition; initial users and zero-service users are retained, right-censored sessions are excluded from completed-session distributions. Both measures use equal user weights. No PDRF service-guarantee failure occurred; all lifetimes are censored at 10 units. Cohort, feasibility, service-integral, trace-hash, saved-control replay and independent zero-cost oracle checks passed.

- `comparison.csv`: all 24 capacity/timing/policy aggregate cells, including zero-cost controls, service, absolute waits, operations and residual accounting.
- `summary.json`: per-run unreserved outcomes; the source sweep retains per-run comparators.
- `validation.json`, `protocol.json` and per-case `calibration.json`/`workload.json`: checks and exact reproduction settings.
- `raw_outputs.zip`: unreserved per-user records and full-allocation logs; original comparator records remain in the source sweep archive.
- Plots: one completed user per point, with zero service included. Accumulated-service plots convert normalized time to seconds.

Reproduction from the repository root (fresh output directory required for the simulation):

```bash
python obsoloted-trajectories/incremental-drf/run_unreserved_catchup.py --output obsoloted-trajectories/incremental-drf/unreserved-catchup-results
python obsoloted-trajectories/incremental-drf/analyse_unreserved_catchup.py
```

Extract both archives before plotting saved data. The runner imports the common timing engine with a reserve parameter whose default remains 7.5%. Starting another workload experiment requires explicit confirmation. Further reserve tuning and heterogeneous-duration experiments were not run by this follow-up.
'''
    # Real merged labels improve reviewability without changing numeric cells.
    lines=report.splitlines(); rendered=[]; i=0
    while i<len(lines):
        if lines[i].startswith('| Capacity |') or lines[i].startswith('| Timescale |'):
            block=[]
            while i<len(lines) and lines[i].startswith('|'):
                block.append([v.strip() for v in lines[i].strip('|').split('|')]);i+=1
            heads=block[0]; rows=block[2:]; groups=(0,1) if heads[0]=='Timescale' else (0,)
            rendered+=['<table>','<thead><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in heads)+'</tr></thead>','<tbody>']
            for ri,row in enumerate(rows):
                cells=[]
                for ci,value in enumerate(row):
                    attr=''
                    if ci in groups:
                        if ri and row[:ci+1]==rows[ri-1][:ci+1]:continue
                        span=1
                        while ri+span<len(rows) and rows[ri+span][:ci+1]==row[:ci+1]:span+=1
                        if span>1:attr=f' rowspan="{span}"'
                    cells.append(f'<td{attr}>'+html.escape(value)+'</td>')
                rendered.append('<tr>'+''.join(cells)+'</tr>')
            rendered+=['</tbody>','</table>']
        else:
            rendered.append(lines[i]);i+=1
    (root/'README.md').write_text('\n'.join(rendered)+'\n')
    raw=sorted(root.glob('*/users.csv.gz'))+sorted(root.glob('*/full_allocations.json.gz'))
    archive=root/'raw_outputs.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for p in raw:z.write(p,str(p.relative_to(root)))
    write_json(root/'raw_archive_manifest.json',dict(file=archive.name,size=archive.stat().st_size,
               sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),members=[str(p.relative_to(root)) for p in raw]))
    print(json.dumps(table,indent=2))


if __name__=='__main__':main()
