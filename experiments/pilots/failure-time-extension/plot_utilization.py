"""Replay selected windows and plot recorded allocation-interval averages."""
import argparse
import csv
import json
import math
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import run_dynamic as sim


class Windows:
    def __init__(self, windows, capacity, step=.25):
        self.capacity = list(map(float, capacity))
        self.windows = []
        for name, start, end in windows:
            size = math.ceil((end-start)/step)
            self.windows.append({'name':name,'start':start,'end':end,'step':step,
                                 'area':[[0.,0.] for _ in range(size)]})

    def __call__(self, start, end, used):
        for w in self.windows:
            left=max(start,w['start']); right=min(end,w['end'])
            if right<=left:
                continue
            i=max(0,min(len(w['area'])-1,int((left-w['start'])/w['step'])))
            while left<right and i<len(w['area']):
                boundary=min(w['end'],w['start']+(i+1)*w['step'])
                stop=min(right,boundary)
                for r in range(2):
                    w['area'][i][r]+=(stop-left)*used[r]/self.capacity[r]
                left=stop; i+=1

    def rows(self):
        result=[]
        for w in self.windows:
            for i,area in enumerate(w['area']):
                start=w['start']+i*w['step']; end=min(w['end'],start+w['step'])
                result.append({'window':w['name'],'start':start,'end':end,
                               'integrated_utilization_1':area[0],'integrated_utilization_2':area[1],
                               'average_utilization_1':area[0]/(end-start),
                               'average_utilization_2':area[1]/(end-start)})
        return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--static-results',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    p.add_argument('--results',type=Path,default=Path(__file__).resolve().parent/'results')
    args=p.parse_args()
    summary=json.loads((args.results/'summary.json').read_text())
    full=list(csv.DictReader((args.results/'intervals.csv').open()))
    old_attempts=list(csv.DictReader((args.results/'attempts.csv').open()))
    second=float(old_attempts[1]['time'])
    static,ratio,capacity,demands=sim.load_inputs(args.static_results,F('1.999'))
    windows=Windows([('first_100',0.,100.),('second_recomputation',second-20,second+20)],capacity)
    config=SimpleNamespace(seed=20261123,arrival_rate=200.,departure_rate=1.,
                           horizon=second+20,k='1.999',observe=windows)
    row,intervals,attempts=sim.trial(0,config,static,ratio,capacity,demands)
    assert len(attempts)==len(old_attempts)==2
    for new,old in zip(attempts,old_attempts):
        for key in ['time','computed_k_exact','starts_applied','stops_applied']:
            assert str(new[key])==old[key],(key,new[key],old[key])
    for new,old in zip(intervals[:2],full[:2]):
        for key in ['start','end','integrated_utilization_1','integrated_utilization_2']:
            assert math.isclose(float(new[key]),float(old[key]),rel_tol=1e-12,abs_tol=1e-9)
    rows=windows.rows()
    sim.csv_file(args.results/'utilization_windows.csv',rows)
    metadata={'bin_width':.25,'windows':[(w['name'],w['start'],w['end']) for w in windows.windows],
              'replay_horizon':config.horizon,'replay_arrivals':row['arrivals'],
              'verified':'Both original recomputation times, exact k values, applied changes, and completed-interval integrals reproduced.'}
    (args.results/'utilization_replay.json').write_text(json.dumps(metadata,indent=2)+'\n')

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'svg.hashsalt':'dpdrf-time-utilization'})
    fig,axs=plt.subplots(3,1,figsize=(11,10),constrained_layout=True)
    colors=['#1769aa','#c45c18']
    for r,color in enumerate(colors,1):
        for j,item in enumerate(full):
            axs[0].plot([float(item['start']),float(item['end'])],
                        [100*float(item[f'average_utilization_{r}'])]*2,
                        color=color,lw=2.3,label=f'Resource {r}' if j==0 else None)
        for ax,name,origin in [(axs[1],'first_100',0),(axs[2],'second_recomputation',second)]:
            data=[x for x in rows if x['window']==name]
            edges=[x['start']-origin for x in data]+[data[-1]['end']-origin]
            ax.stairs([100*x[f'average_utilization_{r}'] for x in data],edges,
                      color=color,lw=1,label=f'Resource {r}')
    axs[0].set_xscale('symlog',linthresh=1)
    axs[0].set_xlim(0,float(summary['runs'][0]['observed_duration']))
    axs[0].set_title('Whole trajectory: averages over allocation intervals (not instantaneous utilization)')
    axs[0].set_xlabel('Elapsed time / mean session duration (log scale after time 1)')
    for i,item in enumerate(old_attempts):
        t=float(item['time'])
        axs[0].axvline(t,color='black',ls='--',lw=.8)
        axs[0].text(t,97,f'  Recompute {i+1}: t={t:,.2f}',rotation=90,va='top',fontsize=8)
    axs[1].set_title('First 100 time units: measured 0.25-unit utilization averages')
    axs[1].axvline(float(old_attempts[0]['time']),color='black',ls='--',lw=1)
    axs[1].set_xlim(0,100)
    axs[1].set_xlabel('Elapsed time / mean session duration')
    axs[2].set_title(f'Around the second recomputation (t={second:,.2f}): measured 0.25-unit averages')
    axs[2].axvline(0,color='black',ls='--',lw=1)
    axs[2].set_xlim(-20,20)
    axs[2].set_xlabel('Time relative to second recomputation / mean session duration')
    for ax in axs:
        ax.set_ylim(0,100)
        ax.set_ylabel('Allocated utilization (%)')
        ax.grid(alpha=.2)
        ax.legend(loc='lower right')
    fig.savefig(args.results/'utilization_over_time.svg',metadata={'Date':None})
    fig.savefig(args.results/'utilization_over_time.png',dpi=150)
    plt.close(fig)
    print(json.dumps(metadata))


if __name__=='__main__':
    main()
