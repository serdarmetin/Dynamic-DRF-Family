#!/usr/bin/env python3
"""Build manuscript tables/figures from saved evidence; never run simulations."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parent
P=['nonreset_drf','reset_drf','unreserved_dpdrf','dpdrf']
N=[r'NR-DRF',r'R-DRF',r'DPDRF ($\beta=0$)',r'DPDRF ($\beta=.075$)']
COLORS=['#cc861d','#1765ad','#25974c','#bd3d71']


def write_json(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n')


def save_table(name,caption,label,headers,rows,alignment=None,size='small'):
    spec=alignment or 'l'+'r'*(len(headers)-1)
    content='\\begin{table}[t]\n\\centering\\'+size+'\n\\caption{'+caption+'}\n\\label{'+label+'}\n'
    content+='\\begin{tabular}{'+spec+'}\n\\toprule\n'+' & '.join(headers)+r' \\'+'\n\\midrule\n'
    content+='\n'.join(' & '.join(row)+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabular}\n\\end{table}\n'
    (ROOT/'tables'/name).write_text(content)


def representative_data():
    path=ROOT/'data'/'representative-service.csv'
    if path.exists():return
    exp=ROOT.parent/'experiments'/'incremental-drf-pilot'
    rows=[]
    for rep in (0,1):
        for parent in ('sweep-batch-01','unreserved-catchup-results'):
            file=exp/parent/f's0.15-c4-r{rep}'/'users.csv.gz'
            with gzip.open(file,'rt') as f:
                for r in csv.DictReader(f):
                    if r['timing']=='one_second' and int(r['completed']):
                        rows.append(dict(policy=r['policy'],replicate=rep,user_id=r['user_id'],
                                         ds=r['ds'],average_share=r['average_share'],
                                         integrated_share=r['integrated_share'],initial=r['initial']))
    cohorts=[{(r['replicate'],r['user_id']) for r in rows if r['policy']==p} for p in P]
    assert all(c==cohorts[0] for c in cohorts)
    assert len(rows)==4*len(cohorts[0])
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    representative_data()
    sweep=list(csv.DictReader((ROOT/'data'/'sweep.csv').open()))
    duration=list(csv.DictReader((ROOT/'data'/'durations.csv').open()))
    reserve=json.loads((ROOT/'data'/'reserve-summary.json').read_text())['pooled']
    assert len(sweep)==108 and len(duration)==96
    lookup={(float(r['spread']),int(r['capacity']),r['timing'],r['policy']):r for r in sweep}
    rows=[]
    for key,name in [('dpdrf','Plain DPDRF'),('cutoff_reserve_2p5',r'Extended, $\beta=.025$'),
                     ('cutoff_reserve_7p5',r'Extended, $\beta=.075$'),('cutoff_reserve_10',r'Extended, $\beta=.10$')]:
        r=reserve[key]
        rows.append([name,f"{100*r['utilization'][0]:.2f} / {100*r['utilization'][1]:.2f}",
                     f"{r['full_recomputations']:,}",f"{r['policy_cpu_seconds']:.3f}",
                     f"{r['incumbent_starts']:,} / {r['incumbent_stops']:,}"])
    save_table('plain.tex','Historical matched pilot: utilization (R1/R2, percent), full updates, controller CPU seconds and incumbent task-unit starts/stops. Totals cover four 100-unit traces, initial $k_0=1.999$, instantaneous scheduling. CPU instrumentation and workloads match across these rows.','tab:plain',
               ['Configuration',r'$U_1/U_2$ (\%)','Updates','CPU (s)','Starts/stops'],rows,size='footnotesize')
    rows=[];responses=[]
    for timing,time in [('one_second','1 s'),('one_minute','60 s')]:
        for cap in (1,4):
            for i,(p,name) in enumerate(zip(P,N)):
                r=lookup[.15,cap,timing,p]
                a=r'\multirow{8}{*}{'+time+'}' if cap==1 and i==0 else ''
                b=r'\multirow{4}{*}{$\times '+str(cap)+'$}' if i==0 else ''
                rows.append([a,b,name,f"{float(r['util_1']):.2f}/{float(r['util_2']):.2f}",
                             f"{float(r['busy_percent']):.3f}",f"{float(r['mean_full_attempts']):.1f}",
                             f"{float(r['mean_stops']):,.0f}"])
                responses.append([a,b,name,f"{float(r['mean_wait_ms']):.4f}",
                                  r['unserved']+'/'+r['completed'],f"{100*float(r['J_p05']):.5f}",
                                  f"{float(r['mean_starts']):,.0f}"])
    save_table('system.tex','Representative main-sweep results at reference spread 0.15. Utilization R1/R2 and scheduler busy are percentages. Full attempts and scheduler-induced stops are mean counts per 10-unit repetition; initial filling is included in utilization/busy but excluded from subsequent-attempt counts. Stops exclude external departures.','tab:system',
               ['Mean','Cap.','Configuration',r'$U_1/U_2$','Busy','Attempts','Stops'],rows,'llllrrr','footnotesize')
    save_table('response.tex','Same representative cells as Table~\\ref{tab:system}. Absolute mean first-service waiting includes zero waits among served completed users. Unserved counts pool both repetitions. $J_i$ p05 uses percent dominant share times normalized time; multiply by 1 or 60 for seconds. Starts are mean non-initial task-unit counts, including direct admissions.','tab:response',
               ['Mean','Cap.','Configuration','Wait (ms)','Unserved',r'$J_i$ p05','Starts'],responses,'llllrrr','footnotesize')
    dlookup={(r['law'],int(r['capacity']),r['timing'],r['policy'],r['cohort']):r for r in duration}
    rows=[]
    contrasts={}
    for p,name in zip(P,N):
        contrasts[p]={}
        for law in ('exponential','mixture'):
            v=[float(dlookup[law,c,t,p,'long']['mean_q'])/float(dlookup[law,c,t,p,'short']['mean_q'])
               for c in (1,4) for t in ('one_second','one_minute')]
            contrasts[p][law]=[min(v),max(v)]
        a,b=contrasts[p]['exponential'],contrasts[p]['mixture']
        rows.append([name,f'{a[0]:.3f}--{a[1]:.3f}',f'{b[0]:.3f}--{b[1]:.3f}'])
    save_table('duration.tex','Long/short ratio of equal-user mean session-average dominant shares. Ranges cover two capacities and two physical mappings, with two repetitions pooled per setting. Type labels are independent controls in the exponential baseline. The mixture has a tenfold conditional mean-duration ratio.','tab:duration',
               ['Configuration','Exponential baseline','Duration mixture'],rows,'lrr')
    content=''
    for t,time in [('one_second','One-second'),('one_minute','One-minute')]:
        rows=[]
        for spread in (.05,.15,.25):
            for j,cap in enumerate((1,2,4)):
                row=[r'\multirow{3}{*}{'+str(spread)+'}' if j==0 else '',r'$\times '+str(cap)+'$']
                for p in P:
                    r=lookup[spread,cap,t,p]
                    row.append(f"{float(r['util_1']):.2f}/{float(r['util_2']):.2f}")
                rows.append(row)
        temp='grid-temp.tex'
        save_table(temp,time+' mean sessions: full utilization grid (R1/R2, percent), averaged over two equal-horizon repetitions. These are means, not confidence intervals; individual trial records retain variation.',
                   'tab:grid-'+t,['Spread','Cap.','NR-DRF','R-DRF',r'DP $\beta=0$',r'DP $\beta=.075$'],rows,'llrrrr','footnotesize')
        content+=(ROOT/'tables'/temp).read_text()
    (ROOT/'tables'/'grid-temp.tex').unlink()
    (ROOT/'tables'/'sweep-grid.tex').write_text(content)
    content=''
    for t,time in [('one_second','One-second'),('one_minute','One-minute')]:
        rows=[]
        for cap in (1,4):
            for i,(p,name) in enumerate(zip(P,N)):
                for j,cohort in enumerate(('short','long')):
                    r=dlookup['mixture',cap,t,p,cohort]
                    rows.append([r'\multirow{8}{*}{$\times '+str(cap)+'$}' if i==0 and j==0 else '',
                                 r'\multirow{2}{*}{'+name+'}' if j==0 else '',cohort,
                                 f"{int(r['completed']):,}",f"{int(r['censored']):,}",
                                 f"{100*float(r['q_p05']):.4f}",f"{100*float(r['J_p05']):.5f}"])
        save_table('dur-temp.tex',time+' duration mixture: completed arrivals at or after time 10, pooled over two blocks. Censored arrivals are excluded from service percentiles. Average-share p05 is a percentage; $J_i$ p05 is percent share times normalized time.',
                   'tab:duration-'+t,['Cap.','Configuration','Type','Complete','Censored',r'$\bar q_i$ p05',r'$J_i$ p05'],rows,'lllrrrr','footnotesize')
        content+=(ROOT/'tables'/'dur-temp.tex').read_text()
    (ROOT/'tables'/'dur-temp.tex').unlink();(ROOT/'tables'/'duration-service.tex').write_text(content)
    for name in ('sweep-grid.tex','response.tex','duration-service.tex'):
        path=ROOT/'tables'/name
        path.write_text(path.read_text().replace(r'\begin{table}[t]',r'\begin{table}[H]'))
    plt.rcParams.update({'font.family':'serif','font.size':9,'axes.titlesize':9,
                         'axes.labelsize':9,'legend.fontsize':7.5,'pdf.fonttype':42})
    sample=list(csv.DictReader((ROOT/'data'/'representative-service.csv').open()))
    xmax=max(100*float(r['ds']) for r in sample)
    ymax=max(100*float(r['average_share']) for r in sample)
    fig,axes=plt.subplots(2,2,figsize=(7,5.7),sharex=True,sharey=True,layout='constrained')
    for ax,p,name,color,label in zip(axes.flat,P,N,COLORS,'abcd'):
        vals=[r for r in sample if r['policy']==p]
        x=[100*float(r['ds']) for r in vals];y=np.array([100*float(r['average_share']) for r in vals])
        ax.scatter(x,y,s=3,alpha=.20,color=color,linewidths=0,rasterized=True)
        ax.plot([0,xmax],[0,xmax],'--',lw=.7,color='#333333')
        ax.set_yscale('symlog',linthresh=1);ax.set_xlim(0,xmax*1.025);ax.set_ylim(-.025,max(1,ymax)*1.12)
        ax.set_title(f'({label}) '+name.replace(r'\beta',r'\beta')+f'\n{len(vals):,} users; {sum(y==0):,} zero service')
        ax.grid(alpha=.2)
    fig.supxlabel(r'Per-task dominant share $ds_i$ (\%)'.replace(r'\%', '%'))
    fig.supylabel('Session-average dominant share (%)')
    fig.savefig(ROOT/'figures'/'service-distribution.pdf',dpi=300);plt.close(fig)
    settings=[2.5,4,5,6,7.5,10]
    keys=['cutoff_reserve_2p5','cutoff_reserve_4','cutoff_reserve_5','cutoff_reserve_6','cutoff_reserve_7p5','cutoff_reserve_10']
    fig,axes=plt.subplots(2,2,figsize=(7,5.5),layout='constrained')
    for resource,color in enumerate(('#1765ad','#cc861d')):
        axes[0,0].plot(settings,[100*reserve[k]['utilization'][resource] for k in keys],'o-',color=color,ms=3,label=f'Resource {resource+1}')
        axes[0,0].axhline(100*reserve['dpdrf']['utilization'][resource],ls=':',lw=.8,color=color)
    axes[0,0].set_ylabel('Rolling utilization (%)');axes[0,0].legend();axes[0,0].set_title('(a) Utilization; dotted: plain DPDRF')
    for ax,field,label in [(axes[0,1],'full_recomputations','Full recomputations'),(axes[1,0],'policy_cpu_seconds','Controller CPU (s)')]:
        ax.plot(settings,[reserve[k][field] for k in keys],'o-',color='#bd3d71',ms=3)
        ax.axhline(reserve['dpdrf'][field],color='#555555',ls=':',lw=.8)
        ax.set_ylabel(label)
    axes[0,1].set_title('(b) Full recomputations');axes[1,0].set_title('(c) Computation; dotted: plain DPDRF')
    for field,label,color in [('incumbent_starts','Starts','#25974c'),('incumbent_stops','Stops','#cc861d')]:
        axes[1,1].plot(settings,[reserve[k][field] for k in keys],'o-',color=color,ms=3,label=label)
    axes[1,1].set_title('(d) Incumbent task changes');axes[1,1].set_ylabel('Task units');axes[1,1].legend()
    for ax in axes.flat:ax.grid(alpha=.2);ax.set_xlabel('Reserve parameter (%)')
    fig.savefig(ROOT/'figures'/'reserve-tradeoff.pdf');plt.close(fig)
    write_json(ROOT/'provenance.json',dict(source='Saved repository evidence; no new workload runs',
        representative_condition=dict(spread=.15,capacity=4,timing='one_second',completed_only=True),
        input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'data').iterdir())},
        duration_contrasts=contrasts,sweep_cells=len(sweep),duration_service_cells=len(duration)))
    print('Built six table inputs, two figures and provenance from saved data.')


if __name__=='__main__':main()
