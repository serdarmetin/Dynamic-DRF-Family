#!/usr/bin/env python3
import csv
import gzip
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent/'extended-results'
rows=list(csv.DictReader((p/'users.csv').open()))
styles={'dpdrf':('DPDRF','#1765ad'),
        'extended_nearest':('Extended + nearest','#25974c'),
        'extended_nearest_reserve_7p5':('Extended + nearest, 7.5% reserve','#bd3d71'),
        'incremental_drf':('Incremental DRF (skip)','#d18414')}
fig=plt.figure(figsize=(13,7),layout='constrained')
gs=fig.add_gridspec(2,2,width_ratios=(1.05,1.2))
a=fig.add_subplot(gs[:,0])
for name,(label,color) in styles.items():
    sample=sorted((100*float(r['average_share']),float(r['observed_duration'])) for r in rows
                  if r['policy']==name and int(r['completed']))
    x=np.array([v for v,w in sample]);weights=np.array([w for v,w in sample])
    a.step(100*np.cumsum(weights)/sum(weights),x,where='pre',label=label,color=color,lw=1.7)
a.set_yscale('symlog',linthresh=.1);a.set_xlim(0,100);a.set_ylim(bottom=0)
a.set_xlabel('Cumulative share of completed user residence time (%)')
a.set_ylabel('Session-average dominant share (%)\nLinear below 0.1%; logarithmic above')
a.set_title('Duration-weighted service quantiles: four trajectories');a.grid(alpha=.25)
a.legend(loc='upper left',fontsize=9)
events=[]
with gzip.open(p/'events.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        if int(r['run'])>0 or int(r['event_index'])>5000:break
        events.append(r)
for resource in (1,2):
    a=fig.add_subplot(gs[resource-1,1])
    for name,(label,color) in styles.items():
        a.step([int(r['event_index']) for r in events],
               [100*float(r[f'{name}_utilization_{resource}']) for r in events],
               where='post',color=color,lw=1,label=label)
    a.set_ylim(60,101);a.grid(alpha=.25);a.set_ylabel(f'Resource {resource} utilisation (%)')
    if resource==1:a.set_title('Run 0: first 5,000 arrival/departure events')
    else:a.set_xlabel('Consecutive event')
fig.suptitle('Extended PDRF: utilisation, service and a retained reserve',fontsize=14)
fig.savefig(p/'extended_comparison.png',dpi=170)
print(p/'extended_comparison.png')
