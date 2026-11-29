"""Boundary and independent-formulation checks for the static pilot."""
from fractions import Fraction as F
from run_pilot import allocation, balance, threshold_events


def main():
    demands = [(1, 1), (2, 2)]
    ratios = [F(2), F(1)]
    base = (F(4), F(4))
    assert allocation(F(3, 2), base, ratios, demands)[0] == [3, 1]
    assert allocation(F(1999, 1000), base, ratios, demands)[0] == [3, 1]
    assert allocation(F(2), base, ratios, demands)[0] == [4, 2]
    events = threshold_events(base, ratios, demands)
    assert len(events) == 2 and events[0]['k_exact'] == '3/2'
    assert events[0]['released_from_buffer_1'] == 1
    assert events[-1]['number_incremented'] == 2

    for ds in [[(1, 1), (2, 2)], [(1, 1), (1, 2)], [(1, 0), (0, 1)]]:
        b, a, shares, calibration = balance(ds, 72)
        assert calibration['balance_relative_error'] < 1e-11
        for k in [F(1), F(1001, 1000), F(3, 2), F(1999, 1000), F(2)]:
            tasks, _, capacity, residual = allocation(k, b, a, ds)
            # Independently recompute shares and the continuous target at the
            # actual capacities, without using the stored scaling ratios.
            actual = [max(F(d[r]) / capacity[r] for r in range(2)) for d in ds]
            totals = [sum(F(d[r]) / share for d, share in zip(ds, actual)) for r in range(2)]
            h = min(capacity[r] / totals[r] for r in range(2) if totals[r])
            reference = [(h / share).numerator // (h / share).denominator for share in actual]
            assert reference == tasks
            for r in range(2):
                scaled = sum(ai * d[r] for ai, d in zip(a, ds))
                rounding = sum((k * ai - int(k * ai)) * d[r] for ai, d in zip(a, ds))
                assert residual[r] == k * (b[r] - scaled) + rounding
    print('Passed: final-task rounding, exact boundary jumps, simultaneous thresholds, '
          'capacity balance, direct full-PDRF comparison, residual decomposition.')


if __name__ == '__main__':
    main()
