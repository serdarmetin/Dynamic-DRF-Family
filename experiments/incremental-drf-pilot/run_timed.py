#!/usr/bin/env python3
"""Timing-aware pilot; calibrated Python operation costs, not a hardware scheduler."""
import argparse
import csv
import gzip
import hashlib
import heapq
import json
import math
import platform
import statistics
import time
from collections import deque
from fractions import Fraction as F
from pathlib import Path
from run_comparison import module, Service


def extended(engine, users, caps, reserve=F(3,40)):
    target,k,counts=engine.full_pdrf(users,caps)
    if counts is None:
        return target,k,None,None
    used=[sum(counts[i]*u.d[r] for i,u in users.items()) for r in range(2)]
    cutoff=None
    for i in sorted(users,key=lambda i:(counts[i]*users[i].weight,i)):
        u=users[i]
        if all(F(used[r]+u.d[r])<=caps[r]*(1-reserve) for r in range(2)):
            cutoff=counts[i]*u.weight
            counts[i]+=1
            for r in range(2):used[r]+=u.d[r]
    return target,k,counts,cutoff


def drain_step(heap, users, used, caps):
    """One heap pop, feasibility check and possible push; shared with calibration."""
    share,i=heapq.heappop(heap)
    if i not in users:
        return i,False,False
    u=users[i]
    assert share==u.tasks*u.weight
    fits=all(used[r]+u.d[r]<=int(caps[r]) for r in range(2))
    if fits:
        u.tasks+=1
        for r in range(2):used[r]+=u.d[r]
        heapq.heappush(heap,(u.tasks*u.weight,i))
    return i,True,fits


def calibrate(engine,ratio,caps,demands):
    data={}
    for n in (100,200,400):
        ds=(demands*((n+len(demands)-1)//len(demands)))[:n]
        cs=tuple(c*n/len(demands) for c in caps)
        full=[];step=[];reset=[];counts=[]
        for rep in range(31):
            users={i:engine.User(d,engine.weight(d,ratio)) for i,d in enumerate(ds)}
            start=time.process_time_ns();extended(engine,users,cs)
            elapsed=(time.process_time_ns()-start)/1e9
            if rep:full.append(elapsed)
            start=time.process_time_ns()
            heap=[(0,i) for i in users];heapq.heapify(heap)
            if rep:reset.append((time.process_time_ns()-start)/1e9)
            used=[0,0];steps=0
            start=time.process_time_ns()
            while heap:
                drain_step(heap,users,used,cs);steps+=1
            elapsed=(time.process_time_ns()-start)/1e9
            if rep:step.append(elapsed/steps);counts.append(steps)
        # Dispatch, exact newcomer arithmetic, resource checks, and heap insertion.
        target,_,_,cutoff=extended(engine,{i:engine.User(d,engine.weight(d,ratio))
                                         for i,d in enumerate(ds)},cs)
        dispatch={}
        for kind in ('dpdrf','drf'):
            samples=[]
            for rep in range(6):
                start=time.process_time_ns()
                for j in range(3000):
                    d=ds[j%n];w=engine.weight(d,ratio)
                    if kind=='dpdrf':
                        g=target.numerator//(target.denominator*w)
                        if cutoff is not None and g*w<=cutoff:g+=1
                        all(g*d[r]<=int(cs[r]) for r in range(2))
                    else:
                        h=[(j,0)];heapq.heappush(h,(w,1));heapq.heappop(h)
                if rep:samples.append((time.process_time_ns()-start)/3e12)
            dispatch[kind]=statistics.median(samples)
        data[str(n)]=dict(full_dpdrf_seconds=statistics.median(full),
                         drf_step_seconds=statistics.median(step),
                         drf_reset_seconds=statistics.median(reset),
                         dpdrf_dispatch_seconds=dispatch['dpdrf'],
                         drf_dispatch_seconds=dispatch['drf'],
                         drf_full_steps=statistics.median(counts),
                         full_dpdrf_range=[min(full),max(full)])
    return dict(python=platform.python_version(),platform=platform.platform(),
                repetitions=30,by_population=data,
                scope='Process CPU, observer/logging excluded; Python implementation calibration. '
                      'Per-step mean charges failed-fit checks as well as grants. '
                      'Dispatch is a microbenchmark approximation, not an instruction-level model.')


class Timed:
    def __init__(self,kind,engine,ratio,caps,demands,calibration,seconds_per_unit,reset_enabled=True,reserve=F(3,40)):
        self.kind,self.engine,self.ratio,self.caps=kind,engine,ratio,caps
        self.reset_enabled=reset_enabled
        self.reserve=F(reserve)
        assert 0<=self.reserve<1
        self.cf=tuple(map(float,caps));self.limit=tuple(map(int,caps))
        self.costs=calibration['by_population'];self.scale=seconds_per_unit
        self.cost_cache={}
        self.users={i:engine.User(d,engine.weight(d,ratio)) for i,d in enumerate(demands)}
        self.pool=set(self.users);self.used=[0,0];self.area=[0.,0.];self.now=0.
        self.service=Service(caps)
        for i,d in enumerate(demands):self.service.add(i,d,0.,True)
        self.queue=deque();self.heap=[];self.blocked=[];self.wake=False
        self.action=None;self.done=math.inf;self.busy_time=0.;self.failed=False
        self.attempts=0;self.initial=True;self.filling=False;self.resetting=False
        self.starts=self.stops=self.departure_stops=self.initial_starts=0
        self.steps=0;self.max_queue=0;self.log=[];self.zero_cancelled=0
        self.reference=[0,0];self.target=None;self.cutoff=None
        self.full()

    def cost(self,key):
        if self.scale==math.inf:return 0.
        n=max(len(self.pool),1)
        if (n,key) in self.cost_cache:return self.cost_cache[(n,key)]
        knots=sorted(map(int,self.costs))
        # Linear interpolation between measured populations; proportional outside.
        if n<=knots[0]:v=self.costs[str(knots[0])][key]*n/knots[0]
        elif n>=knots[-1]:v=self.costs[str(knots[-1])][key]*n/knots[-1]
        else:
            a,b=next((a,b) for a,b in zip(knots,knots[1:]) if a<=n<=b)
            f=(n-a)/(b-a);v=(1-f)*self.costs[str(a)][key]+f*self.costs[str(b)][key]
        value=v/self.scale;self.cost_cache[(n,key)]=value
        return value

    def advance(self,t):
        assert t>=self.now
        for r in range(2):self.area[r]+=(t-self.now)*self.used[r]/self.cf[r]
        if self.action is not None:self.busy_time+=t-self.now
        self.service.advance(t);self.now=t

    def change(self,i,count,initial=False):
        u=self.users[i];delta=count-u.tasks
        if delta>0:
            if initial:self.initial_starts+=delta
            else:self.starts+=delta
        else:self.stops-=delta
        for r in range(2):self.used[r]+=delta*u.d[r]
        u.tasks=count;self.service.change(i,count,self.now)

    def schedule(self,action,dt):
        assert self.action is None
        self.action=action;self.done=self.now+dt

    def full(self):
        self.attempts+=int(not self.initial)
        if self.kind=='drf':
            assert self.initial or self.reset_enabled
            self.reset_stops=sum(self.users[i].tasks for i in self.pool)
            self.reset_starts_base=self.starts
            for i in self.pool:self.change(i,0)
            self.filling=self.resetting=True
            self.schedule(('reset',),self.cost('drf_reset_seconds'))
        else:
            subset={i:self.users[i] for i in self.pool}
            result=extended(self.engine,subset,self.caps,self.reserve)
            self.schedule(('full',result),self.cost('full_dpdrf_seconds'))

    def external(self,event):
        t,kind,i,d=event;self.advance(t)
        if kind=='arrival':
            self.users[i]=self.engine.User(d,self.engine.weight(d,self.ratio))
            self.service.add(i,d,t);self.queue.append((kind,i))
        else:
            u=self.users[i]
            self.service.close(i,t,True)
            for r in range(2):self.used[r]-=u.tasks*u.d[r]
            self.departure_stops+=u.tasks
            self.pool.discard(i);del self.users[i]
            self.queue.append((kind,i));self.wake=True
        self.max_queue=max(self.max_queue,len(self.queue))

    def complete(self):
        self.advance(self.done);action=self.action;self.action=None;self.done=math.inf
        tag=action[0]
        if tag=='full':
            target,k,counts,cutoff=action[1]
            if counts is None:
                self.failed=True;return
            # Departed users receive no assignment from the stale snapshot.
            old_starts,old_stops=self.starts,self.stops
            was_initial=self.initial
            live=[(i,count) for i,count in counts.items() if i in self.users]
            for i,count in live:
                if count<self.users[i].tasks:self.change(i,count,initial=self.initial)
            for i,count in live:
                if count>=self.users[i].tasks:self.change(i,count,initial=self.initial)
            self.target,self.cutoff=target,cutoff
            self.reference=self.used.copy();self.initial=False
            self.log.append(dict(time=self.now,kind='full_completed',k=float(k),
                initial=int(was_initial),area=self.area.copy(),
                recomputation_starts=self.starts-old_starts,recomputation_stops=self.stops-old_stops,
                residual_percent=[100*(1-self.used[r]/self.cf[r]) for r in range(2)]))
        elif tag=='reset':
            self.heap=[(0,i) for i in self.pool];heapq.heapify(self.heap)
            self.blocked=[];self.wake=False
        elif tag=='step':
            share,i=action[1:];self.steps+=1
            if i in self.pool:
                u=self.users[i];assert share==u.tasks*u.weight
                if all(self.used[r]+u.d[r]<=self.limit[r] for r in range(2)):
                    self.change(i,u.tasks+1,initial=self.initial)
                    heapq.heappush(self.heap,(u.tasks*u.weight,i))
                else:self.blocked.append((share,i))
        elif tag=='event':
            kind,i=action[1:]
            if kind=='departure':
                if self.kind!='drf' and self.pool and not self.filling and any(self.reference) and all(
                    10*self.used[r]<9*self.reference[r] for r in range(2) if self.reference[r]>0):
                    self.full()
            elif i in self.users:
                self.pool.add(i);u=self.users[i]
                if self.kind=='drf':
                    fits=all(self.used[r]+u.d[r]<=self.limit[r] for r in range(2))
                    if self.reset_enabled and not self.filling and not fits:self.full()
                    else:
                        heapq.heappush(self.heap,(0,i));self.filling=True
                else:
                    g=self.target.numerator//(self.target.denominator*u.weight)
                    if g<1 or any(self.used[r]+g*u.d[r]>self.limit[r] for r in range(2)):
                        self.full()
                    else:
                        if self.cutoff is not None and g*u.weight<=self.cutoff and all(
                            self.used[r]+(g+1)*u.d[r]<=self.limit[r] for r in range(2)):g+=1
                        self.change(i,g)
        assert all(0<=self.used[r]<=self.limit[r] for r in range(2))

    def dispatch(self):
        if self.failed or self.action is not None:return
        if self.queue:
            kind,i=self.queue.popleft()
            self.schedule(('event',kind,i),self.cost(self.kind+'_dispatch_seconds'))
        elif self.kind=='drf':
            if self.wake:
                self.heap.extend(self.blocked);self.blocked=[]
                heapq.heapify(self.heap);self.wake=False
                if self.heap:self.filling=True
            if self.heap:
                share,i=heapq.heappop(self.heap)
                self.schedule(('step',share,i),self.cost('drf_step_seconds'))
            elif self.filling:
                self.filling=False
                if self.resetting:
                    was_initial=self.initial
                    self.reference=self.used.copy();self.resetting=False;self.initial=False
                    self.log.append(dict(time=self.now,kind='full_completed',
                        initial=int(was_initial),area=self.area.copy(),
                        recomputation_starts=self.starts-self.reset_starts_base,
                        recomputation_stops=self.reset_stops,
                        residual_percent=[100*(1-self.used[r]/self.cf[r]) for r in range(2)]))

    def finish(self,t):
        self.advance(t);records=self.service.finish(t)
        served=[r['waiting_to_first'] for r in records if r['completed'] and r['waiting_to_first'] is not None]
        return dict(utilization_percent=[100*a/t if t else None for a in self.area],
                    full_attempts=self.attempts,full_completions=len(self.log),
                    full_records=self.log,
                    initial_completed=int(not self.initial),failed=int(self.failed),
                    starts_excluding_initial=self.starts,initial_starts=self.initial_starts,
                    scheduler_stops=self.stops,departure_stops=self.departure_stops,
                    drf_steps=self.steps,controller_busy_percent=100*self.busy_time/t if t else None,
                    max_pending_events=self.max_queue,
                    completed_users=sum(r['completed'] for r in records),
                    unserved_completed=sum(r['completed'] and r['never_served'] for r in records),
                    mean_wait_served=statistics.mean(served) if served else None),records


def trial(trace,kind,engine,ratio,caps,demands,calibration,scale,horizon,reset_enabled=True,reserve=F(3,40)):
    p=Timed(kind,engine,ratio,caps,demands,calibration,scale,reset_enabled,reserve)
    index=0;events=[]
    while True:
        p.dispatch()
        ext=trace[index][0] if index<len(trace) else math.inf
        # At exact ties external departures/arrivals precede a controller completion.
        t=min(ext,p.done,horizon)
        if t==horizon:p.advance(t);break
        if ext<=p.done:
            event=trace[index];p.external(event);index+=1
            events.append(dict(time=t,event=event[1],utilization_1=p.used[0]/p.cf[0],
                               utilization_2=p.used[1]/p.cf[1],pending=len(p.queue)))
        else:p.complete()
        if p.failed:break
    result,records=p.finish(p.now)
    result['horizon']=p.now
    return result,records,events,p


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--capacity-multiplier',default='1')
    args=ap.parse_args();out=args.output
    if out.exists():raise SystemExit('Choose a fresh output directory')
    out.mkdir(parents=True)
    here=Path(__file__).resolve().parent;root=here.parent
    engine=module(root/'failure-time-extension/run_dynamic.py','timed_engine')
    matched=module(root/'matched-pdrf-pilot/run_matched.py','timed_matched')
    multiplier=F(args.capacity_multiplier)
    if multiplier<=0:ap.error('Capacity multiplier must be positive')
    initial_k=F('1.5')*multiplier
    static,ratio,caps,demands=engine.load_inputs(root/'capacity-buffer-pilot/results',initial_k)
    calibration=calibrate(engine,ratio,caps,demands)
    (out/'calibration.json').write_text(json.dumps(calibration,indent=2)+'\n')
    print('Calibration: '+json.dumps(calibration['by_population']['200']),flush=True)
    results=[];users=[];events=[];validation=[];fullrows=[]
    from run_extended import Policy
    for run in range(2):
        trace=list(matched.event_stream(engine,static,demands,run,20261123,200.,1.,10.))
        digest=hashlib.sha256(''.join(f'{t.hex()}|{kind}|{i}|{d[0]}|{d[1]}\n'
                                    for t,kind,i,d in trace).encode()).hexdigest()
        for label,scale in [('zero',math.inf),('1_second',1.),('60_seconds',60.)]:
            for kind in ('dpdrf','drf'):
                result,rows,ev,p=trial(trace,kind,engine,ratio,caps,demands,calibration,scale,10.)
                for row in result.pop('full_records'):
                    fullrows.append(dict(run=run,timing=label,policy=kind,time=row['time'],
                        kind=row['kind'],k=row.get('k',''),
                        residual_1=row['residual_percent'][0],residual_2=row['residual_percent'][1]))
                result.update(run=run,timing=label,policy=kind,trace_sha256=digest)
                results.append(result)
                for row in rows:row.update(run=run,timing=label,policy=kind)
                users.extend(rows)
                for row in ev:row.update(run=run,timing=label,policy=kind)
                events.extend(ev)
                if label=='zero' and kind=='dpdrf':
                    oracle=Policy('oracle',engine,ratio,caps,demands,F('0.075'),arrival_rule='cutoff')
                    for event in trace:oracle.step(event)
                    oracle.advance(10.)
                    assert p.used==oracle.used
                    assert p.attempts==oracle.attempts
                    assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(p.area,oracle.area))
                    validation.append(dict(run=run,zero_dpdrf_matches_existing_kernel=True))
                print(json.dumps({k:v for k,v in result.items() if k!='full_records'}),flush=True)
        with gzip.open(out/f'trace_{run}.json.gz','wt') as f:json.dump(trace,f)
    keys=list(dict.fromkeys(k for r in users for k in r))
    with gzip.open(out/'users.csv.gz','wt',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(users)
    with gzip.open(out/'events.csv.gz','wt',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(events[0]));w.writeheader();w.writerows(events)
    with gzip.open(out/'full_allocations.csv.gz','wt',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(fullrows[0]));w.writeheader();w.writerows(fullrows)
    (out/'summary.json').write_text(json.dumps(dict(results=results,
        parameters=dict(k0=str(initial_k),capacity_multiplier=str(multiplier),
                        reserve='0.075',departure_drop='0.10',runs=2,horizon=10,
                        arrival_rate=200,departure_hazard=1,seconds_per_unit=[None,1,60]),
        capacities=list(map(str,caps)),initial_demands=demands),indent=2)+'\n')
    (out/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')


if __name__=='__main__':main()

