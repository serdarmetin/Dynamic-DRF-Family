#!/usr/bin/env python3
"""Consolidate four-policy sweep records; no workload simulation."""
import csv, gzip, hashlib, html, json, math, statistics as st, zipfile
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

P=['dpdrf','unreserved_dpdrf','reset_drf','nonreset_drf']
N=['DPDRF, 7.5% reserve','DPDRF, no reserve','Resetting DRF','Non-resetting DRF']
COLORS=['#bd3d71','#25974c','#1765ad','#d18414']
SP=['0.05','0.15','0.25']
TS=['zero','one_second','one_minute']


def table(headers,rows,groups=(0,)):
    out=['<table>','<thead><tr>'+''.join('<th>'+html.escape(str(x))+'</th>' for x in headers)+'</tr></thead>','<tbody>']
    for i,row in enumerate(rows):
        cells=[]
        for j,value in enumerate(row):
            attr=''
            if j in groups:
                if i and row[:j+1]==rows[i-1][:j+1]:continue
                length=1
                while i+length<len(rows) and rows[i+length][:j+1]==row[:j+1]:length+=1
                if length>1:attr=f' rowspan="{length}"'
            cells.append(f'<td{attr}>'+html.escape(str(value))+'</td>')
        out.append('<tr>'+''.join(cells)+'</tr>')
    return '\n'.join(out+['</tbody>','</table>'])+'\n\n'


def main():
    here=Path(__file__).resolve().parent
    root=here/'unreserved-sweep-results';old=here/'sweep-batch-01'
    protocol=json.loads((root/'protocol.json').read_text())
    assert protocol['status']=='complete'
    new=json.loads((root/'summary.json').read_text())['results']
    checks=json.loads((root/'validation.json').read_text())
    assert len(new)==len(checks)==54
    assert len({(r['spread'],r['capacity_multiplier'],r['replicate'],r['timing']) for r in new})==54
    assert all(not r['failed'] and r['horizon']==10 for r in new)
    users=defaultdict(list);results=defaultdict(list);full=defaultdict(list)
    trials=[];raw=[]
    for sp in SP:
        for cap in (1,2,4):
            for rep in (0,1):
                case=f's{sp}-c{cap}-r{rep}'
                previous=json.loads((old/case/'summary.json').read_text())
                assert json.loads((root/case/'workload.json').read_text())==previous['metadata']
                subset=[r for r in new if str(r['spread'])==sp and r['capacity_multiplier']==cap and r['replicate']==rep]
                assert len(subset)==3
                for r in previous['results']+subset:
                    trials.append(r);results[sp,cap,r['timing'],r['policy']].append(r)
                for parent in (old,root):
                    with gzip.open(parent/case/'users.csv.gz','rt') as f:
                        for r in csv.DictReader(f):
                            if not int(r['completed']):continue
                            ds,q,J,d=(float(r[k]) for k in ('ds','average_share','integrated_share','observed_duration'))
                            assert d>0 and math.isclose(q*d,J,rel_tol=1e-10,abs_tol=1e-13)
                            # ds,q,J,duration,rep,ID,wait,initial,never-served
                            data=(ds,q,J,d,rep,int(r['user_id']),
                                  None if r['waiting_to_first']=='' else float(r['waiting_to_first']),
                                  int(r['initial']),int(r['never_served']))
                            users[sp,cap,r['timing'],r['policy']].append(data)
                    with gzip.open(parent/case/'full_allocations.json.gz','rt') as f:
                        for r in json.load(f):full[sp,cap,r['timing'],r['policy'],rep].append(r)
                raw += [root/case/'users.csv.gz',root/case/'full_allocations.json.gz']
    assert len(trials)==216
    cells=[]
    for sp in SP:
        for cap in (1,2,4):
            for t in TS:
                cohorts=[{(r[4],r[5]) for r in users[sp,cap,t,p]} for p in P]
                assert all(c==cohorts[0] for c in cohorts)
                factor=60 if t=='one_minute' else 1
                for p in P:
                    rr=results[sp,cap,t,p];data=users[sp,cap,t,p]
                    assert len(rr)==2
                    waits=[r[6] for r in data if r[6] is not None]
                    newcomers=[r[6] for r in data if not r[7] and r[6] is not None]
                    x=dict(spread=sp,capacity=cap,timing=t,policy=p,completed=len(data),
                           unserved=sum(r[8] for r in data),mean_wait_ms=1000*factor*st.mean(waits),
                           newcomer_mean_wait_ms=1000*factor*st.mean(newcomers),
                           p95_wait_ms=1000*factor*quantiles(waits)['p95'],
                           p99_wait_ms=1000*factor*quantiles(waits)['p99'],
                           J_p05=quantiles([r[2] for r in data])['p05'],
                           J_p01=quantiles([r[2] for r in data])['p01'],
                           mean_full_attempts=st.mean(r['full_attempts'] for r in rr),
                           mean_starts=st.mean(r['starts_excluding_initial'] for r in rr),
                           mean_stops=st.mean(r['scheduler_stops'] for r in rr),
                           mean_initial_starts=st.mean(r['initial_starts'] for r in rr),
                           mean_max_pending_events=st.mean(r['max_pending_events'] for r in rr),
                           busy_percent=st.mean(r['controller_busy_percent'] for r in rr))
                    for r in range(2):
                        uv=[z['utilization_percent'][r] for z in rr]
                        x[f'util_{r+1}']=st.mean(uv);x[f'util_{r+1}_min']=min(uv)
                        x[f'util_{r+1}_max']=max(uv);x[f'util_{r+1}_sd']=st.stdev(uv)
                        area=duration=0
                        for rep in (0,1):
                            ff=full[sp,cap,t,p,rep]
                            for i,row in enumerate(ff):
                                dt=(ff[i+1]['time'] if i+1<len(ff) else 10)-row['time']
                                assert dt>=0
                                area+=dt*row['residual_percent'][r];duration+=dt
                        x[f'post_full_residual_{r+1}']=area/duration if duration else None
                    cells.append(x)
    assert len(cells)==108
    with (root/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cells[0]));w.writeheader();w.writerows(cells)
    write_json(root/'all_policy_trials.json',trials)
    lookup={(r['spread'],r['capacity'],r['timing'],r['policy']):r for r in cells}
    pairs=[]
    for sp in SP:
        for cap in (1,2,4):
            for t in TS:
                for other in ('dpdrf','reset_drf','nonreset_drf'):
                    for resource in range(2):
                        a={r['replicate']:r['utilization_percent'][resource] for r in results[sp,cap,t,'unreserved_dpdrf']}
                        b={r['replicate']:r['utilization_percent'][resource] for r in results[sp,cap,t,other]}
                        diff=[a[k]-b[k] for k in (0,1)]
                        pairs.append(dict(spread=sp,capacity=cap,timing=t,comparator=other,resource=resource+1,
                                          mean_pp=st.mean(diff),min_pp=min(diff),max_pp=max(diff),sample_sd=st.stdev(diff)))
    with (root/'paired_effects.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(pairs[0]));w.writeheader();w.writerows(pairs)
    gallery=['# Four-policy service scatterplots\n',
             'Each point is one completed user, with equal weights and both repetitions pooled. Zero-service users are retained; right-censored sessions are excluded. Rows identify reference demand spread; columns identify policies. Axes match across policies and capacities for a metric/timescale.\n']
    for t in ('one_second','one_minute'):
        seconds=60 if t=='one_minute' else 1
        for metric in ('average','accumulated'):
            ymax=max(100*(r[1] if metric=='average' else r[2]*seconds)
                     for key,data in users.items() if key[2]==t for r in data)
            xmax=max(100*r[0] for key,data in users.items() if key[2]==t for r in data)
            for cap in (1,2,4):
                fig,axes=plt.subplots(3,4,figsize=(16,10),sharex=True,sharey=True,layout='constrained')
                for ri,sp in enumerate(SP):
                    for ci,(p,name,color) in enumerate(zip(P,N,COLORS)):
                        ax=axes[ri,ci];data=users[sp,cap,t,p]
                        x=np.array([100*r[0] for r in data])
                        y=np.array([100*(r[1] if metric=='average' else r[2]*seconds) for r in data])
                        ax.scatter(x,y,s=3,alpha=.18,color=color,linewidths=0,rasterized=True)
                        if metric=='average':ax.plot([0,xmax],[0,xmax],'--',color='#333333',lw=.8)
                        ax.set_yscale('symlog',linthresh=1)
                        ax.set_ylim(-.025,max(1,ymax)*1.1);ax.set_xlim(0,xmax*1.025)
                        ax.grid(alpha=.2);ax.set_title(f'{name}\n{len(data):,} users; {int(sum(y==0)):,} zero service',fontsize=9)
                        if ci==0:ax.set_ylabel(f'Reference spread {sp}')
                fig.supxlabel('Per-task dominant share (%)')
                fig.supylabel('Session-average dominant share (%)' if metric=='average' else 'Accumulated service (%·seconds)')
                fig.suptitle(f'{seconds}-second mean session; capacity ×{cap}\nMatched completed users; two repetitions pooled\n'
                             'Y-axis linear to 1, logarithmic above'+
                             ('; dashed line: one task throughout session' if metric=='average' else ''),fontsize=11)
                name=f'{metric}-{t}-capacity-{cap}.png'
                fig.savefig(root/name,dpi=150);plt.close(fig)
                gallery.append(f'## {seconds}-second mean sessions, capacity ×{cap}: {metric}\n\n![Service]({name})\n')
    (root/'SCATTERPLOTS.md').write_text('\n'.join(gallery))
    fig,axes=plt.subplots(4,3,figsize=(12,11),layout='constrained')
    limit=max(abs(r['mean_pp']) for r in pairs if r['timing']!='zero')
    for ri,(t,r) in enumerate([(t,r) for t in ('one_second','one_minute') for r in (1,2)]):
        for ci,other in enumerate(('dpdrf','reset_drf','nonreset_drf')):
            matrix=np.array([[next(v['mean_pp'] for v in pairs if v['spread']==sp and v['capacity']==cap and
                                  v['timing']==t and v['resource']==r and v['comparator']==other)
                              for cap in (1,2,4)] for sp in SP])
            ax=axes[ri,ci];im=ax.imshow(matrix,cmap='RdBu',vmin=-limit,vmax=limit)
            for y in range(3):
                for x in range(3):ax.text(x,y,f'{matrix[y,x]:+.2f}',ha='center',va='center')
            ax.set_xticks(range(3),['×1','×2','×4']);ax.set_yticks(range(3),SP)
            ax.set_title('No-reserve minus '+N[P.index(other)],fontsize=9)
            ax.set_ylabel(f'{1 if t=="one_second" else 60}s, R{r}\nReference spread')
    fig.colorbar(im,ax=axes.ravel().tolist(),label='Utilization difference (percentage points)')
    fig.savefig(root/'utilization_regions.png',dpi=150);plt.close(fig)
    gains=[v['mean_pp'] for v in pairs if v['timing']!='zero' and v['comparator']=='dpdrf']
    rates=[lookup[sp,cap,t,'unreserved_dpdrf']['mean_full_attempts']/lookup[sp,cap,t,'dpdrf']['mean_full_attempts']
           for sp in SP for cap in (1,2,4) for t in ('one_second','one_minute')]
    wins={t:sum(v['mean_pp']>0 for v in pairs if v['timing']==t and v['comparator']=='reset_drf')
          for t in ('one_second','one_minute')}
    highlights=dict(utilization_gain_range_pp=[min(gains),max(gains)],
                    recomputation_ratio_range=[min(rates),max(rates)],wins_vs_reset=wins,resource_cells_per_timescale=18)
    write_json(root/'highlights.json',highlights)
    report=f"""# Four-policy DPDRF/DRF comparison

27 November 2026. Completed catch-up: **42 additional unreserved trials**, combined with 12 saved catch-up trials and 162 original comparator trials (216 policy trials).

## Design

Three reference demand spreads (0.05, 0.15, 0.25), capacity scales 1×/2×/4×, two independent replicate blocks and three timing conditions (zero, one-second and one-minute mean residence). Each workload starts with 200 users, Poisson arrivals at 200 per normalized unit, independent exponential sessions of mean one unit, and horizon 10 units. Reference demand spread is distinct from the actual dominant-share standard deviation.

All policies share declared integer demands, exact capacities and event traces. Zero-reserve DPDRF retains the one-pass extension, current pre-extra cutoff arrivals, net incumbent changes and 10% departure-drop trigger. No-reserve removes the protected target, not incidental rounding or demand-mix residuals.

Original comparator trials and the initial twelve catch-up trials are reused. New cases run in GitHub Actions. Paired unreserved/reserved full-kernel timing ratios adjust only saved full-DPDRF costs; dispatch and DRF costs remain unchanged. This preserves the saved calibration anchor across machines. Raw paired measurements and exact settings are retained; these are prototype costs, not production measurements.

## Utilization and computation

Total-capacity utilization integrates the full window, including scheduler computation and unfinished intervals. Entries average two equal-length repetitions. Removing the reserve changes utilization by {min(gains):+.2f} to {max(gains):+.2f} percentage points per resource; full-attempt counts are {min(rates):.1f}–{max(rates):.1f} times reserved DPDRF's.

Unreserved DPDRF exceeds resetting DRF's mean utilization in {wins['one_second']}/18 resource cells at the one-second mapping and {wins['one_minute']}/18 at the one-minute mapping. These are descriptive cell counts, not hypothesis tests. Paired repetition ranges and standard deviations are retained in [paired_effects.csv](paired_effects.csv).

"""
    for t in ('one_second','one_minute'):
        report+=f"### {1 if t=='one_second' else 60}-second mean sessions\n\n"
        rows=[]
        for sp in SP:
            for cap in (1,2,4):
                rows.append([sp,'×'+str(cap)]+[f"{lookup[sp,cap,t,p]['util_1']:.2f}% / {lookup[sp,cap,t,p]['util_2']:.2f}%" for p in P])
        report+=table(['Spread','Capacity']+[n+' R1 / R2' for n in N],rows)
        rows=[[sp,'×'+str(cap)]+[f"{lookup[sp,cap,t,p]['busy_percent']:.3f}%" for p in P]
              for sp in SP for cap in (1,2,4)]
        report+="Scheduler busy (% of elapsed time):\n\n"+table(['Spread','Capacity']+N,rows)
    report+="""![Utilization differences](utilization_regions.png)

## Per-user service

The [scatterplot gallery](SCATTERPLOTS.md) covers all capacities, spreads and both physical timescales. Each point is one completed user; initial users and zero service are retained. Both repetitions are pooled with equal user weights. Right-censored sessions are excluded from completed-session distributions. Completed cohorts match across all four algorithms.

Session-average share divides accumulated service by duration. Accumulated service also reflects session duration and is converted to seconds in the plots. These are complementary distributional measurements, not a temporal max-min theorem.

![Session-average service: one-second mean, capacity ×4](average-one_second-capacity-4.png)

![Session-average service: one-minute mean, capacity ×4](average-one_minute-capacity-4.png)

## Allocation changes and admission

Scheduler busy includes initialization and subsequent allocation computation. It excludes execution-side interruption, checkpoint/restore, migration and context-switch delay. Incumbent tasks can continue while DPDRF computes.

Reduced task changes are a separate contribution from reduced scheduler computation. We count starts and stops rather than equating each operation with an operating-system context switch. Applying changes can entail deployment-specific state handling and execution disruption. Those costs are not estimated here; separate operation counts support later assessment.

[Performance tables](PERFORMANCE.md) report full attempts, task starts/stops, absolute mean first-service waiting, unserved departures and fifth-percentile accumulated service. Waiting includes zero waits among served completed users. Unserved departures remain in service distributions. Raw records distinguish initialization, scheduler changes and external departures.

## Buffer accounting

Reserved resources are available to newcomers, so total capacity remains the system utilization denominator. [Supporting residual tables](PERFORMANCE.md#buffer-accounting) distinguish actual rolling residuals from time-weighted post-full residual references. Their difference describes net subsequent depletion or accumulation, not event-by-event attribution. The nominal 7.5% constraint applies to extension extras and is not an exact rolling-buffer target.

## Validation and limitations

All 54 saved-default replay checks (12 reused, 42 new), 18 independent zero-cost unreserved oracle checks, exact trace hashes, feasibility, integral identities and matched-cohort checks passed. No guarantee failure occurred within these 10-unit windows; lifetime observations are censored. Two independent workload blocks support descriptive comparisons, not final uncertainty or production claims. Heterogeneous session durations remain untested.

- [comparison.csv](comparison.csv): all 108 aggregate cells, including zero-cost controls, repetition variation, queues, computation, service, waits, operations and residuals.
- [all_policy_trials.json](all_policy_trials.json): all 216 per-trial metric records; original comparator data are unchanged.
- [summary.json](summary.json), [validation.json](validation.json), [protocol.json](protocol.json): unreserved results, checks and protocol.
- Per-case calibration and workload JSON: exact settings and paired timing measurements.
- Verified split raw archive: unreserved per-user and full-allocation records for all 18 workloads. Shared event traces and comparator records remain in the original sweep archive.

Reproduction requires extracting the source sweep and initial catch-up archives, then running run_unreserved_sweep.py with a fresh output directory and analyse_unreserved_sweep.py. Plotting alone requires extracting this report's archive with the shared assembler. New workload experiments require explicit confirmation; saved-data postprocessing does not launch simulations.
"""
    (root/'README.md').write_text(report)
    detail="# Four-policy performance details\n\nCounts/costs average two matched 10-unit repetitions. Completed-user service and waiting use equal user weights. J is in normalized mean-session units; multiply by 1 or 60 for seconds. Starts exclude initialization; stops exclude external departures. Absolute waiting is in milliseconds.\n\n"
    for t in ('one_second','one_minute'):
        detail+=f"## {1 if t=='one_second' else 60}-second mean sessions\n\n"
        rows=[]
        for sp in SP:
            for cap in (1,2,4):
                for p,name in zip(P,N):
                    v=lookup[sp,cap,t,p]
                    rows.append([sp,'×'+str(cap),name,f"{v['mean_full_attempts']:.1f}",
                                 f"{v['mean_starts']:.0f} / {v['mean_stops']:.0f}",f"{v['mean_wait_ms']:.4f}",
                                 f"{v['unserved']} / {v['completed']}",f"{100*v['J_p05']:.5f}"])
        detail+=table(['Spread','Capacity','Policy','Full attempts','Starts / stops','Mean wait (ms)','Unserved','J p05 (%·unit)'],rows,(0,1))
    detail+="## Buffer accounting\n\nPost-full residual references are held over the following interval and exclude startup before the first completion; rolling residuals include the full window.\n\n"
    rows=[]
    for sp in SP:
        for cap in (1,2,4):
            for t in ('one_second','one_minute'):
                for p,name in zip(P[:2],N[:2]):
                    v=lookup[sp,cap,t,p]
                    rows.append([sp,'×'+str(cap),t,name,
                                 f"{v['post_full_residual_1']:.2f}% / {v['post_full_residual_2']:.2f}%",
                                 f"{100-v['util_1']:.2f}% / {100-v['util_2']:.2f}%"])
    detail+=table(['Spread','Capacity','Timing','Policy','Post-full residual R1/R2','Rolling residual R1/R2'],rows,(0,1,2))
    (root/'PERFORMANCE.md').write_text(detail)
    archive=root/'raw_outputs.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for f in raw:z.write(f,str(f.relative_to(root)))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    content=archive.read_bytes();parts=[]
    for i,start in enumerate(range(0,len(content),4*1024*1024),1):
        data=content[start:start+4*1024*1024];name=f'raw_outputs.zip.part{i:02d}'
        (root/name).write_bytes(data)
        parts.append(dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    write_json(root/'raw_archive_manifest.json',dict(archive=archive.name,bytes=len(content),
               sha256=hashlib.sha256(content).hexdigest(),parts=parts))
    write_json(root/'presentation_validation.json',dict(all_policy_trials=216,aggregate_cells=108,
               matched_completed_cohorts=True,zero_service_retained=True,service_integrals=True,
               raw_archive_verified=True,default_replays=54,unreserved_zero_oracles=18))
    print(json.dumps(highlights,indent=2),flush=True)


if __name__=='__main__':main()
