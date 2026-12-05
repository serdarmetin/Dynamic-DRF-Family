"""Checks for the utilization-trigger variant and its shared random streams."""
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import argparse
import run_policy as policy


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine',type=Path,default=Path(__file__).resolve().parents[3]/'experiments' / 'pilots/failure-time-extension'/'run_dynamic.py')
    p.add_argument('--static-results',type=Path,default=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer'/'results')
    options=p.parse_args()
    engine=policy.load_engine(options.engine)
    args=SimpleNamespace(static_results=options.static_results,
                         wall_seconds=20.,max_events=5120)
    summary,intervals,attempts,prefix,trace,codes=policy.simulate(args,engine)
    reference=summary['initial_utilization']
    for attempt in attempts:
        if attempt['trigger']=='utilization_drop':
            assert all(attempt[f'utilization_before_{r+1}']/reference[r]<.9 for r in range(2))
        if attempt['success']:
            reference=[attempt[f'utilization_after_{r+1}'] for r in range(2)]
    first=attempts[0]
    assert first['trigger']=='utilization_drop'
    # Reproduce the original policy up to the first new trigger. Its values
    # must agree at every prior event, not merely in an aggregate statistic.
    static,ratio,capacity,demands=engine.load_inputs(args.static_results,F('1.999'))
    observed={}
    def callback(start,end,used,arrivals,departures):
        observed[arrivals+departures]=tuple(used)
    original=SimpleNamespace(seed=20261123,arrival_rate=200.,departure_rate=1.,
                             horizon=first['time'],k='1.999',event_observe=callback)
    engine.trial(0,original,static,ratio,capacity,demands)
    for index in range(first['event_index']):
        assert observed[index]==(trace[0][index],trace[1][index])
    # An oversized newcomer must fail without applying the proposed allocation.
    fake=SimpleNamespace(User=engine.User,weight=engine.weight,full_pdrf=engine.full_pdrf,
                         sampler=lambda params,rng:lambda:(5,1),
                         load_inputs=lambda path,k:({'parameters':{}},F(1),(F(1999,1000),F(1999,1000)),[(1,1)]))
    short=SimpleNamespace(static_results=args.static_results,wall_seconds=20.,max_events=5120)
    failed=policy.simulate(short,fake)
    assert failed[0]['failed'] and failed[2][-1]['success']==0
    assert failed[0]['applied_recomputation_starts']==failed[0]['applied_recomputation_stops']==0
    print('Passed: 10% trigger and reference resets, exact post-event accounting, '
          'same random trajectory before policy divergence, failure without applying allocation.')


if __name__=='__main__':
    main()
