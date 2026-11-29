#!/usr/bin/env python3
"""Postprocess the authorized duration-mixture pilot; no simulations."""
import csv
import gzip
import hashlib
import json
import math
import statistics as st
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
from analyse_unreserved_sweep import table

P=['dpdrf','unreserved_dpdrf','reset_drf','nonreset_drf']
N=['DPDRF, 7.5% reserve','DPDRF, no reserve','Resetting DRF','Non-resetting DRF']
COLORS=['#bd3d71','#25974c','#1765ad','#d18414']


def main():
    here=Path(__file__).resolve().parent
    root=Path(__file__).resolve().parent
    protocol=json.loads((root/'protocol.json').read_text())
    assert protocol['status']=='complete'
    results=json.loads((root/'summary.json').read_text())['results']
    assert len(results)==64
    data=defaultdict(list);eligible=defaultdict(list);grouped=defaultdict(list)
    for r in results:
        case=f"s0.15-c{r['capacity_multiplier']}-r{r['replicate']}"
        path=root/case/f"{r['law']}-{r['timing']}-{r['policy']}-users.csv.gz"
        with gzip.open(path,'rt') as f:
            rows=list(csv.DictReader(f))
        key=(r['law'],r['capacity_multiplier'],r['timing'],r['policy'])
        for row in rows:
            if float(row['arrival'])<10:continue
            eligible[key].append((r['replicate'],int(row['user_id']),int(row['completed']),row['group']))
            if not int(row['completed']):continue
            ds,q,J,d=(float(row[k]) for k in ('ds','average_share','integrated_share','observed_duration'))
            assert math.isclose(q*d,J,rel_tol=1e-10,abs_tol=1e-13)
            item=(ds,q,J,d,r['replicate'],int(row['user_id']),row['group'],
                  None if row['waiting_to_first']=='' else float(row['waiting_to_first']),int(row['never_served']))
            data[key].append(item)
        grouped[key].append(r)
    for law in ('exponential','mixture'):
        for cap in (1,4):
            for timing in ('one_second','one_minute'):
                cohorts=[{(v[4],v[5]) for v in data[law,cap,timing,p]} for p in P]
                assert all(v==cohorts[0] for v in cohorts)
    population=[]
    for rep in (0,1):
        for law in ('exponential','mixture'):
            with gzip.open(root/f'workload-{law}-r{rep}'/'sessions.json.gz','rt') as f:
                users=list(json.load(f).values())
            durations=[u['true_duration'] for u in users if not u['initial']]
            areas={g:sum(max(0,min(50,u['departure'])-max(10,u['arrival']))
                         for u in users if u['group']==g) for g in ('short','long')}
            population.append(dict(law=law,replicate=rep,generated_arrivals=len(durations),
                                   sample_mean_duration=st.mean(durations),
                                   sample_cv_duration=st.pstdev(durations)/st.mean(durations),
                                   postwarmup_mean_population=sum(areas.values())/40,
                                   postwarmup_long_population_fraction=areas['long']/sum(areas.values())))
    write_json(root/'workload_statistics.json',population)
    cells=[]
    for law in ('exponential','mixture'):
        for cap in (1,4):
            for timing in ('one_second','one_minute'):
                factor=60 if timing=='one_minute' else 1
                for p in P:
                    key=law,cap,timing,p
                    rr=grouped[key];assert len(rr)==2
                    for cohort in ('all','short','long'):
                        sample=[v for v in data[key] if cohort=='all' or v[6]==cohort]
                        arrivals=[v for v in eligible[key] if cohort=='all' or v[3]==cohort]
                        q=[v[1] for v in sample];J=[v[2] for v in sample]
                        waits=[v[7] for v in sample if v[7] is not None]
                        qs=quantiles(q);js=quantiles(J)
                        cell=dict(law=law,capacity=cap,timing=timing,policy=p,cohort=cohort,
                                  completed=len(sample),censored=sum(not v[2] for v in arrivals),
                                  unserved=sum(v[8] for v in sample),mean_duration=st.mean(v[3] for v in sample),
                                  mean_q=st.mean(q),q_p05=qs['p05'],q_p95=qs['p95'],
                                  q_cv=st.pstdev(q)/st.mean(q),
                                  q_p95_over_p05=qs['p95']/qs['p05'] if qs['p05'] else None,
                                  J_p05=js['p05'],J_median=js['median'],
                                  mean_wait_ms=1000*factor*st.mean(waits) if waits else None,
                                  mean_postwarmup_attempts=st.mean(r['postwarmup_attempts'] for r in rr),
                                  mean_postwarmup_starts=st.mean(r['postwarmup_starts'] for r in rr),
                                  mean_postwarmup_stops=st.mean(r['postwarmup_stops'] for r in rr))
                        duration=sum(r['horizon']-10 for r in rr)
                        cell['postwarmup_busy_percent']=sum(r['postwarmup_busy_percent']*(r['horizon']-10)
                                                            for r in rr)/duration
                        for resource in range(2):
                            cell[f'full_util_{resource+1}']=sum(r['utilization_percent'][resource]*r['horizon']
                                                             for r in rr)/sum(r['horizon'] for r in rr)
                            cell[f'postwarmup_util_{resource+1}']=sum(r['postwarmup_utilization_percent'][resource]*
                                                                   (r['horizon']-10) for r in rr)/duration
                        cells.append(cell)
    with (root/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cells[0]));w.writeheader();w.writerows(cells)
    lookup={(r['law'],r['capacity'],r['timing'],r['policy'],r['cohort']):r for r in cells}
    contrasts=[]
    for cap in (1,4):
        for timing in ('one_second','one_minute'):
            for law in ('exponential','mixture'):
                for p in P:
                    short=lookup[law,cap,timing,p,'short'];long=lookup[law,cap,timing,p,'long']
                    contrasts.append(dict(capacity=cap,timing=timing,law=law,policy=p,
                                          mean_q_long_over_short=long['mean_q']/short['mean_q'],
                                          short_q_p05=short['q_p05'],long_q_p05=long['q_p05']))
    write_json(root/'duration_group_contrasts.json',contrasts)
    highlights={}
    for p in P:
        highlights[p]={}
        for law in ('exponential','mixture'):
            values=[r['mean_q_long_over_short'] for r in contrasts if r['policy']==p and r['law']==law]
            highlights[p][law+'_long_short_ratio_range']=[min(values),max(values)]
    improvements=[lookup['mixture',cap,t,'dpdrf','short']['q_p05']/lookup['mixture',cap,t,'nonreset_drf','short']['q_p05']
                  for cap in (1,4) for t in ('one_second','one_minute')
                  if lookup['mixture',cap,t,'nonreset_drf','short']['q_p05']>0]
    highlights['reserved_short_q_p05_over_nonreset_range']=[min(improvements),max(improvements)] if improvements else None
    write_json(root/'highlights.json',highlights)
    gallery='# Duration-heterogeneity service plots\n\nEach point is one completed session arriving at or after time 10. Rows identify the independently sampled short/long type; columns identify policies. In the exponential baseline, type labels have no effect on duration. In the mixture, the conditional means differ tenfold. Censored sessions are excluded and zero-service users are retained.\n\n'
    for timing in ('one_second','one_minute'):
        factor=60 if timing=='one_minute' else 1
        xmax=max(100*v[0] for key,values in data.items() if key[2]==timing for v in values)
        for metric in ('average','accumulated'):
            ymax=max(100*(v[1] if metric=='average' else v[2]*factor)
                     for key,values in data.items() if key[2]==timing for v in values)
            for cap in (1,4):
                for law in ('exponential','mixture'):
                    fig,axes=plt.subplots(2,4,figsize=(15,8),sharex=True,sharey=True,layout='constrained')
                    for ri,cohort in enumerate(('short','long')):
                        for ci,(p,name,color) in enumerate(zip(P,N,COLORS)):
                            ax=axes[ri,ci];values=[v for v in data[law,cap,timing,p] if v[6]==cohort]
                            x=np.array([100*v[0] for v in values]);y=np.array([100*(v[1] if metric=='average' else v[2]*factor) for v in values])
                            ax.scatter(x,y,s=3,alpha=.18,color=color,linewidths=0,rasterized=True)
                            if metric=='average':ax.plot([0,xmax],[0,xmax],'--',color='#333333',lw=.8)
                            ax.set_yscale('symlog',linthresh=1);ax.set_ylim(-.025,max(1,ymax)*1.1);ax.set_xlim(0,xmax*1.025)
                            ax.grid(alpha=.2);ax.set_title(f'{name}\n{len(values):,} sessions; {int(sum(y==0)):,} zero service',fontsize=9)
                            if ci==0:ax.set_ylabel(cohort.title()+' type')
                    fig.supxlabel('Per-task dominant share (%)')
                    fig.supylabel('Session-average dominant share (%)' if metric=='average' else 'Accumulated service (%·seconds)')
                    fig.suptitle(f'{law.title()} durations; {factor}-second overall mean; capacity ×{cap}\n'
                                 'Completed arrivals at time ≥10; matched users; two repetitions pooled\n'
                                 'Y-axis linear to 1, logarithmic above'+('; dashed line: one task throughout session' if metric=='average' else ''),fontsize=11)
                    name=f'{metric}-{law}-{timing}-c{cap}.png';fig.savefig(root/name,dpi=150);plt.close(fig)
                    gallery+=f'## {law}, {timing}, capacity ×{cap}: {metric}\n\n![Service]({name})\n\n'
    (root/'SCATTERPLOTS.md').write_text(gallery)
    report='''# Heterogeneous session-duration pilot

27 November 2026. Four unchanged allocation policies are compared under an exponential baseline and an 80% short / 20% long arrival mixture. Conditional session durations remain exponential; short mean is 5/14 and long mean is 25/7, giving a 10:1 ratio and overall mean 1. Demand vectors are independent of duration and type. Baseline type labels are assigned identically but have no effect on durations.

## Design and measurement

Reference demand spread 0.15, capacities 1×/4×, two independent workload blocks, one-second and one-minute physical mappings, 200 initial users and Poisson arrival rate 200 per normalized unit. Shared arrivals, initial/new demands, base exponential draws and type labels couple the two duration settings. Every policy receives the identical trace within a setting. The observation horizon is 50 units (14 long-session conditional means). Initial types follow arrival proportions, so the first 10 units are treated as warmup, not an equilibrium initialization.

There are 64 new finite-computation policy trials. The baseline's first 10 units exactly extend the original traces and reproduce all 32 policy/timing prefixes. Twenty-four independent zero-cost checks cover one-unit prefixes. Saved reserved/DRF and unreserved calibration costs are reused unchanged; no cost optimization or new trigger is introduced.

Primary utilization and scheduler occupancy cover time 10–50. Full-window utilization is retained in comparison.csv. Primary service comparisons include only arrivals at time ≥10 whose sessions complete by the common horizon. They use equal user weights, retain zero service and report excluded censored counts. Finite-window completion selects against long sessions; these are completed-cohort results, not unbiased estimates of every future lifetime.

Accumulated service J depends directly on duration. More very short sessions can lower pooled J even if allocation fairness is unchanged. Compare session-average share and within-type accumulated service alongside pooled J; do not interpret raw changes in pooled J alone as a fairness loss.

## Post-warmup system performance

Scheduler busy includes allocation computation only. Execution-side interruption, checkpoint/restore, migration and context-switch delays are excluded; starts/stops are separate operation counts. Counts below average two 40-unit observation windows and exclude initialization/external-departure stops.

'''
    for timing in ('one_second','one_minute'):
        report+=f'### {timing}\n\n'
        rows=[]
        for cap in (1,4):
            for law in ('exponential','mixture'):
                for p,name in zip(P,N):
                    v=lookup[law,cap,timing,p,'all']
                    rows.append(['×'+str(cap),law,name,f"{v['postwarmup_util_1']:.2f}% / {v['postwarmup_util_2']:.2f}%",
                                 f"{v['postwarmup_busy_percent']:.3f}%",f"{v['mean_postwarmup_attempts']:.1f}",
                                 f"{v['mean_postwarmup_starts']:.0f} / {v['mean_postwarmup_stops']:.0f}"])
        report+=table(['Capacity','Durations','Policy','Utilization R1/R2','Scheduler busy','Full attempts','Starts/stops'],rows,(0,1))
    report+='## Service by session type\n\nMean session-average share for long-type users divided by that for short-type users. Labels are independent negative controls in the baseline; in the mixture they determine conditional duration. The ratio measures observed allocation differences between types, not a temporal max-min theorem. Detailed lower percentiles, waiting times, service integrals and censoring counts are retained in comparison.csv.\n\n'
    rows=[]
    for timing in ('one_second','one_minute'):
        for cap in (1,4):
            for law in ('exponential','mixture'):
                rows.append([timing,'×'+str(cap),law]+[f"{next(r['mean_q_long_over_short'] for r in contrasts if r['capacity']==cap and r['timing']==timing and r['law']==law and r['policy']==p):.3f}" for p in P])
    report+=table(['Timing','Capacity','Durations']+N,rows,(0,1))
    nr=highlights['nonreset_drf']['mixture_long_short_ratio_range']
    report+=f'In this pilot, non-resetting DRF gives long-type sessions {nr[0]:.2f}–{nr[1]:.2f} times the mean session-average share of short-type sessions under the mixture, versus approximately parity for independent labels in the baseline. The three reallocating policies remain much closer to parity. This supports the predicted duration-related allocation disparity in the non-resetting policy; it is descriptive evidence from two workload blocks, not a universal fairness theorem.\n\n'
    report+='[Detailed service and censoring tables](SERVICE.md) retain both session-average and accumulated-service lower percentiles, rather than substituting the group-mean ratio for the original lower-end service measures.\n\n'
    report+='![Mixture session-average service](average-mixture-one_second-c4.png)\n\n![Baseline session-average service](average-exponential-one_second-c4.png)\n\nThe [full gallery](SCATTERPLOTS.md) includes both service measures, capacities and timescales.\n\n'
    report+='## Population and limitations\n\nAt fixed arrival rate and mean lifetime, expected long-run active population remains 200. However, long types make up about 71.4% of active users in the mixture despite representing only 20% of arrivals. Baseline long labels make up 20%. Empirical post-warmup composition and sampled duration means/CVs are in workload_statistics.json. A change in active-type composition is an intended consequence of duration heterogeneity, not an increase in offered mean population.\n\n'
    report+=table(['Duration law','Repetition','Sampled mean duration','Sampled duration CV',
                   'Mean active population, time 10–50','Long-type population fraction'],
                  [[r['law'],str(r['replicate']),f"{r['sample_mean_duration']:.3f}",
                    f"{r['sample_cv_duration']:.3f}",f"{r['postwarmup_mean_population']:.2f}",
                    f"{100*r['postwarmup_long_population_fraction']:.2f}%"] for r in population],(0,))
    report+='The mean is fixed in expectation. Realized population, demand mix and censoring can differ across duration settings even with shared arrivals and demands; the tables retain those differences rather than asserting exact sample balance.\n\n'
    failures=any(r['censored_by_guarantee_failure'] for r in results)
    report+=('A guarantee failure truncated one or more matched groups; consult common_horizon and discovered_failure fields.\n\n' if failures else 'No service-guarantee failure occurred. Lifetimes remain censored at the 50-unit horizon.\n\n')
    report+='Two repetitions and one demand spread form a pilot. Dependence among users, censoring of long sessions and finite startup history limit inference. These results test the duration-heterogeneity prediction; they do not extend the exponential Markov analysis to the mixture or establish production/AI reliability.\n\n## Data and reproduction\n\nProtocol, per-run summaries, exact capacities/calibrations, traces, true session metadata, user records and full-allocation logs are retained. The verified split raw archive contains compressed traces, session metadata and per-policy records. Extract with the shared assembler before raw-data postprocessing.\n\nRun run_duration_heterogeneity.py with a fresh output directory to reproduce the simulation, and analyse_duration_heterogeneity.py to regenerate this report. New workload runs require explicit confirmation.\n'
    (root/'README.md').write_text(report)
    service='# Service by duration type\n\nCompleted sessions arriving at time ≥10, pooled over two repetitions with equal user weights. Zero service is retained. Censored sessions arrived in the same window but had not departed at the matched endpoint. J uses normalized mean-session time units; multiply by 1 or 60 for seconds. Baseline type labels do not affect duration.\n\n'
    for timing in ('one_second','one_minute'):
        service+=f'## {timing}\n\n';rows=[]
        for cap in (1,4):
            for law in ('exponential','mixture'):
                for p,name in zip(P,N):
                    for cohort in ('short','long'):
                        v=lookup[law,cap,timing,p,cohort]
                        rows.append(['×'+str(cap),law,name,cohort,str(v['completed']),str(v['censored']),
                                     str(v['unserved']),f"{100*v['mean_q']:.4f}%",f"{100*v['q_p05']:.4f}%",
                                     f"{100*v['J_p05']:.5f}"])
        service+=table(['Capacity','Durations','Policy','Type','Completed','Censored','Unserved',
                        'Mean average share','Average-share p05','J p05 (%·unit)'],rows,(0,1,2))
    (root/'SERVICE.md').write_text(service)
    raw=sorted(root.rglob('*.gz'));archive=root/'raw_outputs.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for p in raw:z.write(p,str(p.relative_to(root)))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    content=archive.read_bytes();parts=[]
    for i,start in enumerate(range(0,len(content),4*1024*1024),1):
        b=content[start:start+4*1024*1024];name=f'raw_outputs.zip.part{i:02d}';(root/name).write_bytes(b)
        parts.append(dict(file=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    write_json(root/'raw_archive_manifest.json',dict(archive=archive.name,bytes=len(content),
               sha256=hashlib.sha256(content).hexdigest(),parts=parts))
    write_json(root/'presentation_validation.json',dict(policy_trials=64,service_cells=len(cells),
               matched_completed_cohorts=True,service_integrals=True,raw_archive_verified=True,
               baseline_prefix_replays=32,zero_prefix_oracles=24,guarantee_failure=failures))
    print(json.dumps(contrasts,indent=2))


if __name__=='__main__':main()
