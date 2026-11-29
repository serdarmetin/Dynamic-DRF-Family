#!/usr/bin/env python3
"""Historical Python timing helper; not used by the C experiment workflow.

Retained solely for older experiment runners. Importing this file performs no
measurements. Calling calibrate() is a benchmark and requires approval.
"""
import heapq
import platform
import statistics
import time
from scheduling_reference import extended, drain_step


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

