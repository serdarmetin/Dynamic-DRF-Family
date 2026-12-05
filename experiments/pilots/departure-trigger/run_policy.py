#!/usr/bin/env python3
"""DPDRF with a departure-triggered 10% relative utilization drop rule."""
import argparse
import array
import csv
import hashlib
import heapq
import importlib.util
import json
import math
import random
import sys
import time
from fractions import Fraction as F
from pathlib import Path


def load_engine(path):
    spec=importlib.util.spec_from_file_location('dpdrf_policy_engine',path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module


def csv_file(path,rows):
    if not rows:
        return
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def simulate(args,engine):
    started=time.monotonic(); deadline=started+args.wall_seconds
    static,ratio,capacities,demands=engine.load_inputs(args.static_results,F('1.999'))
    arrival_rng=random.Random(20261123)
    demand_rng=random.Random(20261124)
    duration_rng=random.Random(20261125)
    draw=engine.sampler(static['parameters'],demand_rng)
    users={i:engine.User(d,engine.weight(d,ratio)) for i,d in enumerate(demands)}
    target,k,counts=engine.full_pdrf(users,capacities)
    assert k==F('1.999')
    for i,u in users.items():
        u.tasks=counts[i]
    used=[sum(u.tasks*u.d[r] for u in users.values()) for r in range(2)]
    reference=used.copy()
    initial_used=used.copy()
    cap_float=list(map(float,capacities));cap_floor=[int(v) for v in capacities]
    departures=[(duration_rng.expovariate(1.),i) for i in users];heapq.heapify(departures)
    next_id=len(users);next_arrival=arrival_rng.expovariate(200.)
    now=interval_start=0.
    interval_area=[0.,0.];total_area=[0.,0.]
    arrivals=departed=buffered=0
    arrival_attempts=departure_attempts=successful=starts_total=stops_total=0
    min_users=max_users=len(users)
    failed=False;reason='wall_limit'
    intervals=[];attempts=[];prefix=[]
    trace=[array.array('I',[used[r]]) for r in range(2)]
    codes=array.array('B',[0])
    last_progress=started

    def close_interval(trigger,success):
        duration=now-interval_start
        assert duration>0
        intervals.append({'interval':len(intervals),'start':interval_start,'end':now,
                          'duration':duration,'trigger':trigger,'success':success,
                          'completed':int(trigger!='censored'),
                          'integrated_utilization_1':interval_area[0],
                          'integrated_utilization_2':interval_area[1],
                          'average_utilization_1':interval_area[0]/duration,
                          'average_utilization_2':interval_area[1]/duration})

    while True:
        events=arrivals+departed
        if args.max_events and events>=args.max_events:
            close_interval('censored',0);reason='event_limit';break
        if events%512==0:
            wall=time.monotonic()
            if events and wall-last_progress>=15:
                print(f'elapsed={wall-started:.1f}s time={now:.1f} events={events} '
                      f'arrival_attempts={arrival_attempts} departure_attempts={departure_attempts}',flush=True)
                last_progress=wall
            if events and wall>=deadline:
                close_interval('censored',0);reason='wall_limit';break
        next_departure=departures[0][0] if departures else math.inf
        t=min(next_arrival,next_departure)
        dt=t-now
        for r in range(2):
            reward=dt*used[r]/cap_float[r]
            total_area[r]+=reward;interval_area[r]+=reward
        now=t
        trigger=None;code=0;new_id=None;kind='departure'
        used_before_full=None
        if next_departure<=next_arrival:
            _,i=heapq.heappop(departures)
            old=users.pop(i)
            for r in range(2):
                used[r]-=old.tasks*old.d[r]
            departed+=1
            # Capacity is fixed, so utilization/reference utilization = used/reference used.
            if users and all(10*used[r]<9*reference[r] for r in range(2) if reference[r]>0):
                trigger='utilization_drop';departure_attempts+=1
        else:
            kind='arrival';arrivals+=1
            d=draw();new_id=next_id
            new=engine.User(d,engine.weight(d,ratio))
            new.tasks=target.numerator//(target.denominator*new.weight)
            if new.tasks>=1 and all(used[r]+new.tasks*d[r]<=cap_floor[r] for r in range(2)):
                users[new_id]=new
                for r in range(2):
                    used[r]+=new.tasks*d[r]
                buffered+=1
            else:
                trigger='arrival_fit';arrival_attempts+=1
                # Include the unallocated newcomer in the candidate set only.
                users[new_id]=engine.User(d,new.weight,0)
        if trigger:
            before=used.copy()
            new_target,new_k,new_counts=engine.full_pdrf(users,capacities)
            ok=new_counts is not None
            close_interval(trigger,int(ok))
            starts=stops=0
            if ok:
                for i,u in users.items():
                    change=new_counts[i]-u.tasks
                    starts+=max(0,change);stops+=max(0,-change)
                for i,u in users.items():
                    u.tasks=new_counts[i]
                used=[sum(u.tasks*u.d[r] for u in users.values()) for r in range(2)]
                target=new_target;reference=used.copy()
                successful+=1;starts_total+=starts;stops_total+=stops
                code=1 if trigger=='arrival_fit' else 2
            else:
                failed=True;reason='service_failure'
                if new_id is not None:
                    users.pop(new_id)
                code=3 if trigger=='arrival_fit' else 4
            attempts.append({'attempt':len(attempts),'event_index':arrivals+departed,'time':now,
                             'trigger':trigger,'success':int(ok),'users_after_event':len(users),
                             'computed_k':float(new_k),
                             'starts_applied':starts,'stops_applied':stops,
                             'utilization_before_1':before[0]/cap_float[0],
                             'utilization_before_2':before[1]/cap_float[1],
                             'utilization_after_1':used[0]/cap_float[0],
                             'utilization_after_2':used[1]/cap_float[1]})
            if ok:
                interval_start=now;interval_area=[0.,0.]
        if kind=='arrival' and not failed:
            heapq.heappush(departures,(now+duration_rng.expovariate(1.),new_id))
            next_id+=1;next_arrival=now+arrival_rng.expovariate(200.)
        min_users=min(min_users,len(users));max_users=max(max_users,len(users))
        assert all(0<=used[r]<=cap_floor[r] for r in range(2))
        for r in range(2):
            trace[r].append(used[r])
        codes.append(code)
        if arrivals+departed<=10000:
            prefix.append({'event_index':arrivals+departed,'time':now,'event_type':kind,
                           'trigger':trigger or '', 'used_1':used[0],'used_2':used[1],
                           'utilization_1':used[0]/cap_float[0],
                           'utilization_2':used[1]/cap_float[1],'active_users':len(users)})
        if failed:
            break
    elapsed=time.monotonic()-started
    failed_arrival=int(failed and attempts[-1]['trigger']=='arrival_fit')
    assert len(demands)+arrivals-failed_arrival-departed==len(users)
    arrival_success=sum(x['success'] for x in attempts if x['trigger']=='arrival_fit')
    assert arrivals==buffered+arrival_success+failed_arrival
    assert len(trace[0])==len(trace[1])==len(codes)==arrivals+departed+1
    assert math.isclose(sum(x['duration'] for x in intervals),now,rel_tol=1e-10)
    assert all(math.isclose(sum(x[f'integrated_utilization_{r+1}'] for x in intervals),
                            total_area[r],rel_tol=1e-9) for r in range(2))
    summary={'parameters':{'initial_k':'1.999','initial_users':len(demands),
                           'arrival_rate':200.,'departure_rate_per_user':1.,
                           'relative_drop_threshold':.9,'seed_streams':[20261123,20261124,20261125],
                           'wall_cap_seconds':args.wall_seconds,'maximum_events':args.max_events},
             'elapsed_wall_seconds':elapsed,'stop_reason':reason,'failed':failed,
             'observed_duration':now,'arrivals':arrivals,'departures':departed,
             'events':arrivals+departed,'buffered_arrivals':buffered,
             'arrival_attempts':arrival_attempts,'departure_attempts':departure_attempts,
             'successful_recomputations':successful,'total_attempts':len(attempts),
             'attempt_frequency':len(attempts)/now,
             'arrival_attempt_frequency':arrival_attempts/now,
             'departure_attempt_frequency':departure_attempts/now,
             'applied_recomputation_starts':starts_total,'applied_recomputation_stops':stops_total,
             'minimum_users':min_users,'maximum_users':max_users,
             'pooled_utilization':[x/now for x in total_area],
             'capacities_exact':[str(v) for v in capacities],
             'initial_utilization':[v/cap_float[r] for r,v in enumerate(initial_used)],
             'source_demands_sha256':hashlib.sha256((args.static_results/'demands_and_ratios.csv').read_bytes()).hexdigest(),
             'per_event_trace_points':len(codes),
             'validation':['exact integer threshold test and Fraction PDRF targets',
                           'feasible post-event allocations','arrival and population accounting',
                           'one utilization value per event plus initialization',
                           'interval and whole-run duration/integral agreement']}
    return summary,intervals,attempts,prefix,trace,codes


def plot(output,summary,trace,codes):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'agg.path.chunksize':10000,'path.simplify':False,
                         'font.size':10,'svg.hashsalt':'dpdrf-utilization-trigger-events'})
    n=len(codes)
    fig,axs=plt.subplots(2,1,figsize=(11,7),constrained_layout=True)
    for r,color in enumerate(['#1769aa','#c45c18']):
        from matplotlib.colors import to_rgba
        # Every event contributes an individual point to a fixed-resolution
        # raster. This is display overlap, not window or event averaging.
        height,width=500,1800
        hits=np.zeros((height,width),dtype=bool)
        raw=np.asarray(trace[r])
        capacity=float(F(summary['capacities_exact'][r]))
        for left in range(0,n,1000000):
            right=min(n,left+1000000)
            columns=((np.arange(left,right,dtype=np.int64)*(width-1))//max(1,n-1)).astype(np.int32)
            rows=np.clip((raw[left:right].astype(float)/capacity*(height-1)).astype(np.int32),0,height-1)
            hits[rows,columns]=True
        rgba=np.zeros((height,width,4),dtype=np.float32)
        rgba[hits]=to_rgba(color,.7)
        axs[0].imshow(rgba,origin='lower',extent=[0,n-1,0,100],aspect='auto',interpolation='nearest')
        axs[0].plot([],[],color=color,label=f'Resource {r+1}')
        prefix=min(n,5001)
        u=100*raw[:prefix].astype(float)/capacity
        axs[1].step(np.arange(prefix),u,where='post',color=color,lw=.8,label=f'Resource {r+1}')
    axs[0].set_title('10% utilization-drop policy: every event plotted (points overlap at display resolution)')
    axs[0].set_xlabel('Consecutive event index (all arrivals + departures)')
    axs[1].set_title('First 5,000 events: individual post-event values, no window averaging')
    axs[1].set_xlabel('Consecutive event index')
    axs[1].set_xlim(0,min(n-1,5000))
    for i,code in enumerate(codes[:5001]):
        if code:
            axs[1].axvline(i,color='#555555' if code==1 else '#339944',ls='--',lw=.65,alpha=.6)
    for ax in axs:
        ax.set_ylabel('Allocated utilization (%)');ax.set_ylim(0,100)
        ax.legend(loc='lower right');ax.grid(alpha=.2)
    fig.savefig(output/'utilization_events.png',dpi=140)
    fig.savefig(output/'utilization_events.svg',metadata={'Date':None},dpi=140)
    plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine',type=Path,default=Path(__file__).resolve().parents[3]/'experiments' / 'pilots/failure-time-extension'/'run_dynamic.py')
    p.add_argument('--static-results',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    p.add_argument('--output',type=Path,default=Path('results'))
    p.add_argument('--wall-seconds',type=float,default=150.)
    p.add_argument('--max-events',type=int,default=0)
    p.add_argument('--no-plots',action='store_true')
    args=p.parse_args()
    engine=load_engine(args.engine)
    result=simulate(args,engine)
    summary,intervals,attempts,prefix,trace,codes=result
    args.output.mkdir(parents=True,exist_ok=True)
    csv_file(args.output/'intervals.csv',intervals)
    csv_file(args.output/'attempts.csv',attempts)
    csv_file(args.output/'event_prefix.csv',prefix)
    # Lightweight snapshots at each attempt plus an exact reproducible event
    # count preserve the experiment without storing tens of millions of rows.
    summary['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(args.output.glob('*.csv'))}
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
    if not args.no_plots:
        plot(args.output,summary,trace,codes)


if __name__=='__main__':
    main()
