"""Hand-computable recomputation and deterministic failure-path checks."""
from fractions import Fraction as F
from types import SimpleNamespace
from unittest.mock import patch
import run_dynamic as sim


def main():
    q = F(1)
    users = {0: sim.User((1, 1), 1), 1: sim.User((2, 2), 2)}
    target, k, counts = sim.full_pdrf(users, (F(6), F(6)))
    assert k == F(3, 2) and counts == {0: 3, 1: 1}
    target, k, counts = sim.full_pdrf(users, (F(2), F(2)))
    assert k == F(1, 2) and counts is None
    users = {0: sim.User((1, 1), 1, 4), 1: sim.User((1, 1), 1)}
    target, k, counts = sim.full_pdrf(users, (F(4), F(4)))
    assert k == 2 and counts == {0: 2, 1: 2}
    args = SimpleNamespace(seed=19, arrival_rate=1., departure_rate=1., horizon=100., k='2')
    # Newcomer cannot fit even one task in resource 1. A zero proposal must
    # trigger recomputation and a failed allocation must never be applied.
    with patch.object(sim, 'sampler', return_value=lambda: (5, 1)):
        row, intervals, attempts = sim.trial(0, args, {'parameters': {}}, q, (F(4), F(4)), [(2, 2)])
    assert row['failed'] == 1 and row['zero_task_proposals'] == 1
    assert row['full_attempts'] == 1 and row['successful_recomputations'] == 0
    assert row['applied_recomputation_starts'] == row['applied_recomputation_stops'] == 0
    assert intervals[-1]['ending'] == 'failure' and attempts[-1]['success'] == 0
    print('Passed: final-task rounding, positive-service test, successful recomputation, '
          'zero-task fallback, stop-before-applying failure, event and integral accounting.')


if __name__ == '__main__':
    main()
