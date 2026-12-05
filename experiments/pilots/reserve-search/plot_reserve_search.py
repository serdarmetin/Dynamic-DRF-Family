#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parents[3]/'experiments/pilots'/'reserve-search'
s=json.loads((p/'summary.json').read_text());v=s['pooled'];base=v['dpdrf']['policy_cpu_seconds']
styles=[('dpdrf','Ordinary DPDRF','#1765ad'),('cutoff_reserve_10','10%','#7544a5'),
        ('cutoff_reserve_7p5','7.5%','#bd3d71'),('cutoff_reserve_5','5%','#25974c')]
fig,axes=plt.subplots(1,3,figsize=(13,4.4),layout='constrained')
for resource in range(2):
    a=axes[resource]
    for name,label,color in styles:
        x=v[name]['policy_cpu_seconds']/base;y=v[name]['integrated_utilization'][resource]
        a.scatter(x,y,color=color,s=55)
        a.annotate(label,(x,y),xytext=(5,6),textcoords='offset points',fontsize=10)
    a.set_xlabel('Measured controller CPU / ordinary DPDRF')
    a.set_ylabel(f'Resource {resource+1} integrated utilisation\n(maximum 400 across matched runs)')
    a.set_xlim(.85,3.15);a.grid(alpha=.25)
a=axes[2]
for name,label,color in styles:
    x=v[name]['policy_cpu_seconds']/base
    a.scatter(x,100*v[name]['completed_sessions']['minimum_average_share'],color=color,s=55)
    a.annotate(label,(x,100*v[name]['completed_sessions']['minimum_average_share']),
               xytext=(5,6),textcoords='offset points',fontsize=10)
a.set_xlabel('Measured controller CPU / ordinary DPDRF')
a.set_ylabel('Minimum session-average dominant share (%)')
a.set_xlim(.85,3.15);a.grid(alpha=.25)
fig.suptitle('Reserve search with pre-extra-task cutoff arrivals\nFour matched trajectories; CPU timings are single-execution Python diagnostics',fontsize=12)
fig.savefig(p/'reserve_tradeoff.png',dpi=180)
print(p/'reserve_tradeoff.png')
