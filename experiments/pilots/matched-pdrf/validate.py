"""Focused checks for matched policies and historical trajectory agreement."""
import importlib.util
import math
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import run_matched as matched


def main():
    root = Path(__file__).resolve().parents[3] / 'experiments'
    engine = matched.load_engine(root / 'pilots/failure-time-extension/run_dynamic.py')
    # A departure is released before recomputation; its task stops are direct,
    # while only surviving users contribute to recomputation changes.
    for name in matched.POLICIES:
        p = matched.Policy(name, 0, engine, F(1), (F(10), F(10)), [(1, 1)] * 3)
        p.step((1., 'departure', 0, (1, 1)))
        assert p.direct_stops == 3
        if name == 'arrival_only':
            assert p.attempts == 0 and p.used == [6, 6]
        else:
            assert p.attempts == 1 and p.starts == 4 and p.stops == 0
            assert p.used == p.reference == [10, 10]
        p.finish(2.)
    # Empty systems skip a full call, retain the target, and resume correctly.
    for name in matched.POLICIES:
        p = matched.Policy(name, 0, engine, F(1), (F(10), F(10)), [(1, 1)])
        target, reference = p.target, p.reference.copy()
        p.step((1., 'departure', 0, (1, 1)))
        assert p.attempts == 0 and p.target == target and p.reference == reference
        p.step((2., 'arrival', 1, (1, 1)))
        assert p.used == [10, 10]
        p.finish(3.)
    # A failed candidate is never applied. The newcomer is not left active.
    for name in matched.POLICIES:
        p = matched.Policy(name, 0, engine, F(1), (F('1.999'),) * 2, [(1, 1)])
        p.step((1., 'arrival', 1, (5, 1)))
        assert p.failed and len(p.users) == 1 and p.used == [1, 1]
        assert p.starts == p.stops == 0
        assert p.finish(100.)['observed_duration'] == 1.
    # Final floor is applied to the unrounded full target.
    p = matched.Policy('fresh_pdrf', 0, engine, F(1), (F('4.5'),) * 2, [(1, 1)] * 2)
    assert p.target == F('2.25') and all(u.tasks == 2 for u in p.users.values())

    static, ratio, caps, demands = engine.load_inputs(Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results', F('1.999'))
    args = SimpleNamespace(seed=20261123, arrival_rate=200., departure_rate=1., horizon=5., k='1.999')
    policies = [matched.Policy(name, 0, engine, ratio, caps, demands) for name in matched.POLICIES]
    events = list(matched.event_stream(engine, static, demands, 0, args.seed, 200., 1., 5.))
    for event in events:
        for policy in policies:
            policy.step(event)
    results = [policy.finish(5.) for policy in policies]
    original, _, _ = engine.trial(0, args, static, ratio, caps, demands)
    for key in ('arrivals', 'departures', 'buffered_arrivals', 'full_attempts', 'successful_recomputations'):
        assert results[0][key] == original[key], key
    for r in range(2):
        assert math.isclose(results[0][f'integrated_utilization_{r+1}'],
                            original[f'integrated_utilization_{r+1}'], rel_tol=1e-12)
    assert results[0]['recomputation_starts'] == original['applied_recomputation_starts']
    assert results[0]['recomputation_stops'] == original['applied_recomputation_stops']
    spec = importlib.util.spec_from_file_location('historical_policy', Path(__file__).resolve().parents[3]/'experiments/pilots'/'departure-trigger/run_policy.py')
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    old, _, _, _, trace, _ = previous.simulate(
        SimpleNamespace(static_results=Path(__file__).resolve().parents[3]/'experiments/pilots'/'capacity-buffer/results',
                        wall_seconds=20., max_events=len(events)), engine)
    assert old['events'] == len(events)
    assert old['total_attempts'] == results[1]['full_attempts']
    assert old['applied_recomputation_starts'] == results[1]['recomputation_starts']
    assert old['applied_recomputation_stops'] == results[1]['recomputation_stops']
    for r in range(2):
        area = old['pooled_utilization'][r] * old['observed_duration']
        area += (5. - old['observed_duration']) * trace[r][-1] / float(caps[r])
        assert math.isclose(area, results[1][f'integrated_utilization_{r+1}'], rel_tol=1e-12)
    assert results[2]['full_attempts'] == len(events)
    assert len({row['events'] for row in results}) == 1
    print('Passed: survivor-only departure costs, empty-state handling, final floors, '
          'stop-before-applying failure, matched event counts, exact historical policy '
          'agreement, and fresh allocation at every nonempty event.')


if __name__ == '__main__':
    main()
