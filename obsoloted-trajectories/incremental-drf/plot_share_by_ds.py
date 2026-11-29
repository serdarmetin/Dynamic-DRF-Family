#!/usr/bin/env python3
"""Plot recorded completed-session service against per-task dominant share."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

p=Path(__file__).resolve().parent/'extended-results'
groups={name:[] for name in ('dpdrf','extended_nearest','extended_nearest_reserve_7p5','incremental_drf')}
with (p/'users.csv').open() as f:
    for row in csv.DictReader(f):
        if int(row['completed']) and float(row['observed_duration'])>0:
            groups[row['policy']].append((float(row['ds']),float(row['average_share'])))
styles=[('dpdrf','Ordinary DPDRF','#1765ad'),
        ('extended_nearest','Extended PDRF + nearest arrivals','#25974c'),
        ('extended_nearest_reserve_7p5','Extended + nearest, 7.5% reserve','#bd3d71'),
        ('incremental_drf','Incremental DRF with skipping','#d18414')]
xmax=100*max(v[0] for v in groups['dpdrf'])
ymax=100*max(v[1] for values in groups.values() for v in values)
fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,sharey=True,layout='constrained')
for ax,(name,title,color) in zip(axes.flat,styles):
    values=np.array(sorted(groups[name]))
    ax.scatter(100*values[:,0],100*values[:,1],s=3,alpha=.17,color=color,
               linewidths=0,rasterized=True)
    ax.plot([0,xmax],[0,xmax],ls='--',lw=.9,color='#333333',label='One task throughout session')
    ax.set_yscale('symlog',linthresh=1.)
    ax.set_ylim(-.025,max(1.,ymax)*1.12);ax.set_xlim(0,xmax*1.025)
    ax.yaxis.set_major_locator(FixedLocator([0,.25,.5,.75,1,2,5,10,20,50,100]))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value,_:f'{value:g}'))
    ax.grid(alpha=.2)
    zero=int(np.sum(values[:,1]==0))
    ax.set_title(f'{title}\n{len(values):,} completed users; {zero:,} with zero service',fontsize=11)
axes[0,0].legend(loc='upper left',fontsize=9)
fig.supxlabel(r'Per-task dominant share $ds_i$ (%) — increasing')
fig.supylabel(r'Session-average total dominant share $\bar q_i$ (%)')
fig.suptitle('Per-user service versus demand size — identical axes across policies\n'
             'Each point is one completed user; y-axis linear up to 1%, logarithmic above',fontsize=12)
fig.savefig(p/'share_by_ds.png',dpi=190)
print(p/'share_by_ds.png')
