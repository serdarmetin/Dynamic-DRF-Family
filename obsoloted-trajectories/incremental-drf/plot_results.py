#!/usr/bin/env python3
import csv
import gzip
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent/'results'
rows=list(csv.DictReader((p/'users.csv').open()))
fig=plt.figure(figsize=(12,6.8),layout='constrained')
gs=fig.add_gridspec(2,2,width_ratios=(1.05,1.2))
ax=fig.add_subplot(gs[:,0])
colors={'dpdrf':'#1765ad','incremental_drf':'#d66b1d'}
labels={'dpdrf':'DPDRF','incremental_drf':'Incremental DRF (skip)'}
for name in colors:
    sample=sorted((100*float(r['average_share']),float(r['observed_duration']))
                  for r in rows if r['policy']==name and int(r['completed']))
    x=np.array([a for a,b in sample]); w=np.array([b for a,b in sample])
    ax.step(100*np.cumsum(w)/sum(w),x,where='pre',color=colors[name],label=labels[name],lw=1.8)
ax.set_yscale('symlog',linthresh=.1)
ax.set_xlim(0,100); ax.set_ylim(bottom=0)
ax.set_xlabel('Cumulative share of completed user residence time (%)')
ax.set_ylabel('Session-average dominant share (%)\nLinear below 0.1%; logarithmic above')
ax.set_title('Service distribution: duration-weighted quantiles\nAll four matched trajectories')
ax.legend(loc='upper left'); ax.grid(alpha=.25)
events=[]
with gzip.open(p/'events.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        if int(r['run'])>0 or int(r['event_index'])>5000:
            break
        events.append(r)
for resource in (1,2):
    a=fig.add_subplot(gs[resource-1,1])
    for name,prefix in [('dpdrf','dpdrf'),('incremental_drf','incremental')]:
        a.step([int(r['event_index']) for r in events],
               [100*float(r[f'{prefix}_utilization_{resource}']) for r in events],
               where='post',label=labels[name],color=colors[name],lw=1)
    a.set_ylim(55,101);a.set_ylabel(f'Resource {resource} utilisation (%)');a.grid(alpha=.25)
    if resource==1:
        a.set_title('Post-event utilisation: run 0, first 5,000 events')
    else:
        a.set_xlabel('Consecutive arrival/departure event')
fig.suptitle('Same workload: higher utilisation versus better lower-tail service',fontsize=14)
fig.savefig(p/'service_and_utilization.png',dpi=170)
print(p/'service_and_utilization.png')
