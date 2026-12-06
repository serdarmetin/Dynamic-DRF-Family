#!/usr/bin/env python3
"""Focused deterministic checks; does not run workload experiments."""
import math
from fractions import Fraction as F
from pathlib import Path
from run_comparison import module
import scheduling_reference as t


def main():
    here=Path(__file__).resolve().parent
    engine=module(Path(__file__).resolve().parents[3]/'experiments/pilots/failure-time-extension/run_dynamic.py','timed_validation_engine')
    caps=(F(30),F(30));ratio=F(1);demands=[(3,1),(1,3),(2,2)]
    keys=('full_dpdrf_seconds','drf_step_seconds','drf_reset_seconds',
          'dpdrf_dispatch_seconds','drf_dispatch_seconds')
    cal={'by_population':{str(n):{k:.01 for k in keys} for n in (100,200,400)}}
    for kind in ('dpdrf','drf'):
        result,rows,_,state=t.trial([],kind,engine,ratio,caps,demands,cal,math.inf,1.)
        assert not state.failed
        assert all(u.tasks>=1 for u in state.users.values())
        assert state.used==[sum(u.tasks*u.d[r] for u in state.users.values()) for r in range(2)]
        if kind=='drf':
            users={i:engine.User(d,engine.weight(d,ratio)) for i,d in enumerate(demands)}
            heap=[(0,i) for i in users];used=[0,0]
            while heap:t.drain_step(heap,users,used,caps)
            assert used==state.used
            assert [u.tasks for u in users.values()]==[u.tasks for u in state.users.values()]
        trace=[(.000001,'arrival',3,(3,1)),(.000002,'departure',0,(3,1)),
               (.000003,'departure',3,(3,1)),(.2,'arrival',4,(2,1))]
        result,rows,_,state=t.trial(trace,kind,engine,ratio,caps,demands,cal,1.,1.)
        assert 0 not in state.users and 3 not in state.users
        assert next(r for r in rows if r['user_id']==3)['never_served']==1
        assert state.used==[sum(u.tasks*u.d[r] for u in state.users.values()) for r in range(2)]
        assert all(0<=v<=30 for v in state.used)
    # The initial DRF ramp loses integral utilization; zero time grants the full
    # static assignment immediately. No external events are needed for this check.
    a,_,_,_=t.trial([],'drf',engine,ratio,caps,demands,cal,math.inf,1.)
    b,_,_,_=t.trial([],'drf',engine,ratio,caps,demands,cal,1.,1.)
    assert all(x>y for x,y in zip(a['utilization_percent'],b['utilization_percent']))
    # Saturation followed by a non-fitting arrival must not reset incumbents.
    trace=[(.1,'arrival',3,(3,1)),(.2,'departure',0,(3,1))]
    result,_,_,state=t.trial(trace,'drf',engine,ratio,caps,demands,cal,math.inf,1.,reset_enabled=False)
    assert result['full_attempts']==0 and result['scheduler_stops']==0
    assert state.used==[sum(u.tasks*u.d[r] for u in state.users.values()) for r in range(2)]
    print('Passed: frozen-pool oracle, busy-time arrivals/departures, occupancy, '
          'unserved departure, service integrals, filling-time utilization loss, '
          'and non-resetting saturation/departure behavior.')


if __name__=='__main__':main()

