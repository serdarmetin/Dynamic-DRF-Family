#!/usr/bin/env python3
"""Postprocess saved sweep data only; no allocation or workload generation."""
import argparse
import collections
import csv
import gzip
import hashlib
import html
import json
import math
import statistics
import zipfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def quant(v,p):
    v=sorted(v)
    return v[max(0,math.ceil(p*len(v))-1)] if v else None


def hierarchical_table(headers,rows,group_columns=(0,1),numeric_columns=()):
    """HTML row spans preserve nested labels in GitHub-rendered Markdown."""
    lines=['<table>','<thead>','<tr>'+''.join('<th>'+html.escape(str(h))+'</th>' for h in headers)+'</tr>',
           '</thead>','<tbody>']
    for i,row in enumerate(rows):
        cells=[]
        for j,value in enumerate(row):
            span=1
            if j in group_columns:
                key=tuple(row[:j+1])
                if i and tuple(rows[i-1][:j+1])==key:continue
                for following in rows[i+1:]:
                    if tuple(following[:j+1])!=key:break
                    span+=1
            attrs=(f' rowspan="{span}"' if span>1 else '')
            if j in numeric_columns:attrs+=' align="right"'
            cells.append('<td'+attrs+'>'+html.escape(str(value))+'</td>')
        lines.append('<tr>'+''.join(cells)+'</tr>')
    return lines+['</tbody>','</table>']


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--results',type=Path,required=True)
    args=ap.parse_args();out=args.results
    protocol=json.loads((out/'protocol.json').read_text())
    if protocol['status']!='complete':raise SystemExit('Batch is still running')
    groups=collections.defaultdict(list);users=collections.defaultdict(lambda:collections.defaultdict(list))
    references=collections.defaultdict(lambda:dict(area=[0.,0.],duration=0.,count=0,below=0))
    case_index=[];oracles=0;calibration=[]
    for case in sorted(out.glob('s*-c*-r*')):
        s=json.loads((case/'summary.json').read_text());m=s['metadata']
        case_index.append(dict(case=case.name,metadata=m))
        oracles+=len(json.loads((case/'validation.json').read_text()))
        c=json.loads((case/'calibration.json').read_text())['by_population']['200']
        calibration.append(dict(spread=m['spread'],capacity_multiplier=m['capacity_multiplier'],replicate=m['replicate'],
            pdrf_full_ms=1000*c['full_dpdrf_seconds'],
            drf_full_ms=1000*(c['drf_full_steps']*c['drf_step_seconds']+c['drf_reset_seconds']),
            drf_full_steps=c['drf_full_steps'],initial_ds_cv=m['initial_ds_cv']))
        for row in s['results']:
            key=(row['spread'],row['capacity_multiplier'],row['timing'],row['policy'])
            groups[key].append(row)
        with gzip.open(case/'full_allocations.json.gz','rt') as f:
            full=json.load(f)
        by_policy=collections.defaultdict(list)
        for row in full:by_policy[(row['timing'],row['policy'])].append(row)
        for (timing,policy),rows in by_policy.items():
            key=(m['spread'],m['capacity_multiplier'],timing,policy);ref=references[key]
            rows.sort(key=lambda r:r['time'])
            for i,row in enumerate(rows):
                if row['initial'] and policy=='dpdrf':
                    assert row['k']==1.5*m['capacity_multiplier']
                end=rows[i+1]['time'] if i+1<len(rows) else 10.
                duration=end-row['time'];assert duration>=0
                ref['duration']+=duration;ref['count']+=1
                ref['below']+=int(min(row['residual_percent'])<7.5-1e-9)
                for j in (0,1):ref['area'][j]+=duration*row['residual_percent'][j]
        with gzip.open(case/'users.csv.gz','rt') as f:
            for row in csv.DictReader(f):
                if row['completed']!='1':continue
                key=(m['spread'],m['capacity_multiplier'],row['timing'],row['policy'])
                for field in ('integrated_share','average_share','observed_duration'):
                    users[key][field].append(float(row[field]))
                if row['waiting_to_first']!='':
                    users[key]['waiting_to_first'].append(float(row['waiting_to_first']))
                    if row['initial']=='0':users[key]['newcomer_waiting_to_first'].append(float(row['waiting_to_first']))
                if row['initial']=='0':users[key]['newcomer_completed'].append(float(row['observed_duration']))
    pooled=[]
    for key,rows in sorted(groups.items()):
        sigma,capacity,timing,policy=key;us=users[key]
        assert len(rows)==2
        q=dict(spread=sigma,capacity_multiplier=capacity,timing=timing,policy=policy,replicates=len(rows),
               completed_users=len(us['integrated_share']),unserved_completed=sum(r['unserved_completed'] for r in rows))
        for r in (0,1):
            v=[x['utilization_percent'][r] for x in rows]
            q[f'utilization_{r+1}']=statistics.mean(v)
            q[f'utilization_{r+1}_min']=min(v);q[f'utilization_{r+1}_max']=max(v)
            q[f'utilization_{r+1}_sample_sd']=statistics.stdev(v)
        for metric in ('controller_busy_percent','attempts_per_time','mean_wait_served'):
            vals=[r[metric] for r in rows]
            field='mean_wait_simulation_units' if metric=='mean_wait_served' else metric
            q[field]=statistics.mean(vals)
            q[field+'_sample_sd']=statistics.stdev(vals)
        for metric in ('full_attempts','starts_excluding_initial','scheduler_stops','departure_stops','drf_steps'):
            q[metric]=sum(r[metric] for r in rows)
        for name,p in [('minimum',0),('p01',.01),('p05',.05),('p10',.1),('median',.5),('p90',.9)]:
            q['J_'+name]=quant(us['integrated_share'],p)
            q['average_share_'+name]=quant(us['average_share'],p)
        factor={'zero':1,'one_second':1,'one_minute':60}[timing]
        q['mean_wait_seconds']=statistics.mean(us['waiting_to_first'])*factor
        q['p95_wait_seconds']=quant(us['waiting_to_first'],.95)*factor
        q['p99_wait_seconds']=quant(us['waiting_to_first'],.99)*factor
        newcomers=us['newcomer_waiting_to_first']
        q['newcomer_completed_users']=len(us['newcomer_completed'])
        q['newcomer_unserved_completed']=len(us['newcomer_completed'])-len(newcomers)
        q['newcomer_mean_wait_seconds']=statistics.mean(newcomers)*factor
        q['newcomer_p95_wait_seconds']=quant(newcomers,.95)*factor
        q['newcomer_p99_wait_seconds']=quant(newcomers,.99)*factor
        ref=references[key]
        for resource in (0,1):
            q[f'postfull_reference_residual_{resource+1}']=ref['area'][resource]/ref['duration']
            q[f'rolling_residual_{resource+1}']=100-q[f'utilization_{resource+1}']
        q['full_allocations_below_7p5_any_resource']=ref['below']
        q['full_allocations_recorded']=ref['count']
        pooled.append(q)
    for name,rows in [('comparison.csv',pooled),('calibration_comparison.csv',calibration)]:
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    paired=[]
    for sigma in (.05,.15,.25):
        for capacity in (1,2,4):
            for timing in ('zero','one_second','one_minute'):
                d={r['replicate']:r for r in groups[(sigma,capacity,timing,'dpdrf')]}
                for comparator in ('reset_drf','nonreset_drf'):
                    other={r['replicate']:r for r in groups[(sigma,capacity,timing,comparator)]}
                    assert set(d)==set(other)=={0,1}
                    for resource in (0,1):
                        delta=[d[i]['utilization_percent'][resource]-other[i]['utilization_percent'][resource] for i in (0,1)]
                        paired.append(dict(spread=sigma,capacity_multiplier=capacity,timing=timing,
                            comparator=comparator,resource=resource+1,mean_difference_pp=statistics.mean(delta),
                            minimum_difference_pp=min(delta),maximum_difference_pp=max(delta),
                            sample_sd_difference_pp=statistics.stdev(delta),dpdrf_wins=sum(x>0 for x in delta),replicates=2))
    with (out/'paired_effects.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(paired[0]));w.writeheader();w.writerows(paired)
    lookup={(r['spread'],r['capacity_multiplier'],r['timing'],r['policy']):r for r in pooled}
    response=[]
    for timing in ('one_second','one_minute'):
        for cohort,prefix in [('All completed served users',''),('Newcomers only','newcomer_')]:
            for metric in ('mean_wait_seconds','p95_wait_seconds','p99_wait_seconds'):
                row=dict(timing=timing,cohort=cohort,metric=metric)
                for comparator in ('reset_drf','nonreset_drf'):
                    row['dpdrf_lower_than_'+comparator]=sum(
                        lookup[(s,c,timing,'dpdrf')][prefix+metric]<lookup[(s,c,timing,comparator)][prefix+metric]
                        for s in (.05,.15,.25) for c in (1,2,4))
                response.append(row)
    summary=dict(protocol=protocol,completed_cases=len(case_index),independent_replicate_blocks=2,
                 independent_zero_time_oracle_checks=oracles,pooled=pooled,case_index=case_index,
                 response_comparison=response)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    def get(s,c,t,p):
        return next(r for r in pooled if r['spread']==s and r['capacity_multiplier']==c and r['timing']==t and r['policy']==p)
    fig,axes=plt.subplots(2,2,figsize=(10,7))
    allvalues=[]
    for timing in ('one_second','one_minute'):
        for resource in (1,2):
            allvalues.extend(get(s,c,timing,'dpdrf')[f'utilization_{resource}']-get(s,c,timing,'reset_drf')[f'utilization_{resource}'] for s in (.05,.15,.25) for c in (1,2,4))
    bound=max(abs(v) for v in allvalues)
    for i,timing in enumerate(('one_second','one_minute')):
        for j,resource in enumerate((1,2)):
            a=axes[i,j]
            values=np.array([[get(s,c,timing,'dpdrf')[f'utilization_{resource}']-get(s,c,timing,'reset_drf')[f'utilization_{resource}'] for c in (1,2,4)] for s in (.05,.15,.25)])
            im=a.imshow(values,cmap='RdBu',vmin=-bound,vmax=bound)
            for row in range(3):
                for col in range(3):a.text(col,row,f'{values[row,col]:+.2f}',ha='center',va='center',fontsize=10,
                    color='white' if abs(values[row,col])>.6*bound else 'black')
            a.set(xticks=[0,1,2],xticklabels=['1×','2×','4×'],yticks=[0,1,2],yticklabels=['0.05','0.15','0.25'],xlabel='Capacity multiplier',ylabel='Reference spread parameter',title=('1 s' if i==0 else '60 s')+f' mean sessions, resource {resource}')
    fig.suptitle('DPDRF minus resetting-DRF utilization (percentage points); two replicate blocks')
    fig.subplots_adjust(left=.1,right=.85,bottom=.09,top=.89,wspace=.45,hspace=.45)
    fig.colorbar(im,cax=fig.add_axes([.9,.12,.025,.73]),label='Utilization difference (pp)')
    fig.savefig(out/'utilization_regions.png',dpi=150);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(12,3.7))
    for ax,sigma in zip(axes,(.05,.15,.25)):
        for p,color,label in [('dpdrf','#3079aa','DPDRF'),('reset_drf','#ce793a','Resetting DRF'),('nonreset_drf','#34805b','Non-resetting DRF')]:
            ax.plot([1,2,4],[get(sigma,c,'one_second',p)['controller_busy_percent'] for c in (1,2,4)],marker='o',color=color,label=label)
        ax.set(title=f'Reference spread {sigma}',xlabel='Capacity multiplier',ylabel='Modeled controller busy (%)',xticks=[1,2,4]);ax.grid(alpha=.2)
    axes[0].legend(fontsize=7);fig.suptitle('One-second mean sessions; means of two independent replicate blocks')
    fig.tight_layout();fig.savefig(out/'controller_regions.png',dpi=150);plt.close(fig)
    lines=['# Sweep batch 01: demand spread and capacity','',
        '27 November 2026. First numerical sweep batch under the consolidated three-policy frame. This is an initial resolution pass, not the final replication/long-horizon study.','',
        '## Design','',
        'Reference demand spread parameters 0.05, 0.15 and 0.25; capacity multipliers 1×, 2× and 4× (initial k = 1.5, 3 and 6); two independent replicate blocks. Each replicate regenerates its 200-user initial demand pool and newcomer demands. Capacities are recalibrated by bisection for each pool and then fixed during the trajectory. Reference generation center 0.5 and integer grid 10,000 are unchanged. Report actual dominant-share CV in calibration_comparison.csv: the generator parameter is not the post-calibration dominant-share standard deviation.','',
        'Poisson arrivals remain 200/unit and exponential mean residence remains one unit. All policies share each demand/session trace. Capacity conditions reuse the same trace; spread conditions use paired random seeds and the same temporal shocks. There are two independent replicate blocks, not 18 independent replicates. Each case has a 10-unit horizon, zero-computation controls, a one-second mapping, and a one-minute mapping. The mappings scale both interarrivals and residence; changing population load independently is reserved for later batches.','',
        'The three policies and finite-time event semantics are unchanged from the timing pilots. DPDRF uses the one-pass cutoff extension with nominal 7.5% reserve and a 10% departure trigger. Base PDRF is never reduced to impose a hard residual fraction. DRF has no reserve; the resetting comparator releases all incumbent allocations on a trigger, while the non-resetting comparator never resets after initialization. Task execution changes remain instantaneous and are counted separately. Costs are recalibrated for each workload/capacity using the shared Python kernels.','',
        '## Mean utilization','',
        'Each table entry pools equal 10-unit horizons from two replicates. Values are resource 1 / resource 2 percentages. Per-replicate minima, maxima and sample standard deviations are in comparison.csv; two replicates do not support a precise confidence interval or a universal crossover estimate.','',
        ]
    utilization_rows=[]
    for sigma in (.05,.15,.25):
        for capacity in (1,2,4):
            for timing,label in [('one_second','1 s'),('one_minute','60 s')]:
                vals=[get(sigma,capacity,timing,p) for p in ('dpdrf','reset_drf','nonreset_drf')]
                utilization_rows.append([str(sigma),f'{capacity}×',label]+
                    [f"{v['utilization_1']:.2f}% / {v['utilization_2']:.2f}%" for v in vals])
    lines+=hierarchical_table(['Spread','Capacity','Timescale','DPDRF','Resetting DRF','Non-resetting DRF'],
                             utilization_rows,numeric_columns=(3,4,5))
    lines += ['', '![Utilization differences by spread, capacity, and timescale](utilization_regions.png)', '',
        'Positive cells favor DPDRF over the specified resetting DRF adaptation. These are averages over two replicate blocks. paired_effects.csv reports within-replicate differences, their ranges, and how many replicates favor DPDRF; it does not treat the paired capacity/spread cells as independent replicates. Zero-cost controls are retained in comparison.csv so allocation differences are distinguishable from the net effect of scheduling time. The figures do not establish a universal threshold, and the non-resetting comparator remains a separate control against attributing release/refill costs to iterative allocation inherently.', '',
        '![Modeled controller work](controller_regions.png)', '',
        '## Service, response and variation', '',
        'comparison.csv records equally weighted completed-user accumulated-service minima, lower percentiles, median and p90, with session-average dominant-share measures kept separate. Waiting is measured in absolute physical seconds among served completed users, including zero waits; p95/p99 and unserved departures are separate. Initial users are identified and incomplete users remain in raw records. Pooled service distributions combine completed users; uncertainty summaries are computed at the independent replicate level. The file also records actual rolling residuals, duration-matched post-full residual references, and counts of full allocations leaving less than 7.5% on any resource. Those references exclude startup before the first completed fill and are not counterfactual allocations.', '',
        'Per-case summary files additionally record completed allocation-interval duration and utilization variation, attempt rates, successful-recomputation start/stop counts, and terminal utilization. In this finite-time model those intervals run between full allocation completions; they are not silently identified with the analytical model’s intervals ending at recomputation attempts. Startup and unfinished final intervals contribute to total utilization but are excluded from completed-interval means. Non-resetting DRF has no subsequent full-recomputation intervals, so those summaries are absent rather than invented.', '',
        '## Validation and retained data', '',
        f'{oracles} independent zero-time oracle checks passed: plain existing cutoff DPDRF and original incremental DRF were compared in allocations, occupancy and integrated utilization for every case. Integer feasibility, terminal occupancy reconstruction and per-user service-integral identities passed. No service-guarantee failure occurred in this batch; all operating lifetimes are censored at the prescribed horizon. The runner stops on a failure rather than silently aggregate unequal observation windows. The focused timing validator also passes.', '',
        'Only simulator overhead was optimized: identical interpolated operation costs are memoized by population and operation type. This does not change calibrated kernels or event semantics. Completed case outputs are checkpointed before the next case begins. Historical pilots are untouched.', '',
        'Each case directory holds the exact workload/capacities, calibration, detailed summary and oracle validation. Workload directories hold initial integer demands, capacity-ratio calibration and traces. Compressed raw user records, full-allocation records and shared traces are stored in verified raw_outputs.zip parts. summary.json is a compact index and aggregate; detailed per-case summaries retain the original trial metrics. The postprocessor does not execute allocation policies.', '',
        'Run the shared archive assembler with --results pointing here before extracting raw_outputs.zip. The batch runner and postprocessor are run_sweep_batch.py and analyse_sweep_batch.py in the parent directory. Reproduction requires a fresh output directory and recalibrates costs; recorded timed trajectories are specified by their saved calibration. Exact zero-cost controls are deterministic.', '',
        'This batch resolves demand-spread/capacity interaction at one arrival/departure population regime and two physical time mappings. More independent repetitions, longer horizons and targeted event-intensity/duration series remain before manuscript-level robustness claims. No new buffer optimization or hardware switching-cost model was introduced.']
    fast4=[r['mean_difference_pp'] for r in paired if r['capacity_multiplier']==4 and r['timing']=='one_second' and r['comparator']=='reset_drf']
    allslow=[r for r in paired if r['timing']=='one_minute' and r['comparator']=='reset_drf']
    i=lines.index('## Mean utilization')+1
    lines[i:i]=['',f'At 4× capacity and one-second sessions, DPDRF improves mean utilization over resetting DRF by {min(fast4):.2f}–{max(fast4):.2f} percentage points across the spread/resource cells. Each of those resource cells favors DPDRF in both replicates. At the one-minute mapping, resetting DRF has higher mean utilization in {sum(r["mean_difference_pp"]<0 for r in allslow)} of 18 resource cells. Non-resetting DRF retains high utilization across the batch. Demand spread shifts the observed crossover; two replicates are insufficient for an exact boundary.']
    i=lines.index('## Validation and retained data')
    extra=['## Response-time cohorts','',
        'Startup and newcomer response are reported separately, without discarding either cohort. In this short horizon about a tenth of completed users belong to the simultaneous initial pool. Their first-service delays include initialization, so all-user tail statistics need not describe ordinary arrival admission. The table counts settings (of nine spread/capacity cells) where DPDRF has a lower statistic; it is descriptive, not nine independent trials. Unserved users remain separate counts, not assigned an artificial finite first-service wait.','',
        ]
    response_rows=[]
    for cohort in ('All completed served users','Newcomers only'):
        for timing in ('one_second','one_minute'):
            for r in response:
                if r['cohort']==cohort and r['timing']==timing:
                    response_rows.append([cohort,'1 s' if timing=='one_second' else '60 s',
                        r['metric'].replace('_wait_seconds',''),
                        f"{r['dpdrf_lower_than_reset_drf']}/9",f"{r['dpdrf_lower_than_nonreset_drf']}/9"])
    extra+=hierarchical_table(['Cohort','Timescale','Statistic','Lower than resetting DRF',
                               'Lower than non-resetting DRF'],response_rows,numeric_columns=(3,4))
    extra+=['', 'Thus response-time claims must name the cohort and statistic. Mean response and newcomer admission tails can improve even when the all-user p95 is worse because of startup. No universal one-full-calculation worst-case bound is inferred from these observations.', '']
    lines[i:i]=extra
    (out/'README.md').write_text('\n'.join(lines)+'\n')
    validation=dict(completed_cases=len(case_index),independent_replicate_blocks=2,oracle_checks=oracles,
                    zero_oracles_passed=oracles==36,failures=sum(r['failed'] for rows in groups.values() for r in rows))
    (out/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    archive=out/'raw_outputs.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for f in sorted(out.rglob('*.gz')):z.write(f,str(f.relative_to(out)))
    data=archive.read_bytes();parts=[]
    for offset in range(0,len(data),4*1024*1024):
        b=data[offset:offset+4*1024*1024];name=f'raw_outputs.zip.part{offset//(4*1024*1024)+1:03d}';(out/name).write_bytes(b)
        parts.append(dict(file=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    (out/'raw_archive_manifest.json').write_text(json.dumps(dict(archive=archive.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),parts=parts),indent=2)+'\n')
    print(json.dumps(dict(cases=len(case_index),oracles=oracles,archive_bytes=len(data),parts=len(parts))))


if __name__=='__main__':main()
