"""Independent rational oracle and direct one-resource PDRF checks."""
import itertools
import math
from fractions import Fraction as F
from pathlib import Path
import run_comparison as experiment


class ExactOracle:
    def __init__(self, capacity, theta):
        self.capacity, self.theta = capacity, F(theta)
        self.shares = {}

    def band(self, n):
        lower = self.theta
        index = 0
        while n < lower:
            lower /= 2
            index -= 1
        while n >= 2 * lower:
            lower *= 2
            index += 1
        return index

    def step(self, kind, user_id):
        old_n = len(self.shares)
        if kind == 'arrival':
            self.shares[user_id] = self.capacity / (2 * (old_n + 1))
        else:
            self.shares.pop(user_id)
        n = len(self.shares)
        reset = bool(n and old_n and self.band(n) != self.band(old_n))
        if reset:
            self.shares = {i: self.capacity / (2 * n) for i in self.shares}
        if n:
            assert min(self.shares.values()) * n / self.capacity >= F(1, 4)
        assert sum(self.shares.values(), F(0)) <= self.capacity
        return reset


def compare(published, oracle, kind, user_id, d):
    reset, _ = published.update(kind, user_id, d)
    assert reset == oracle.step(kind, user_id)
    assert published.users.keys() == oracle.shares.keys()
    for i, value in oracle.shares.items():
        assert math.isclose(published.users[i][1], float(value), rel_tol=1e-13)
    assert math.isclose(published.used, float(sum(oracle.shares.values(), F(0))),
                        rel_tol=1e-11, abs_tol=1e-9)
    published.audit()


def main():
    # Noninteger task allocations are retained, including amounts below one task.
    published = experiment.Published(F(10), [], .75)
    oracle = ExactOracle(F(10), .75)
    for i in range(6):
        compare(published, oracle, 'arrival', i, 20)
    assert any(share / d < 1 for d, share in published.users.values())
    for i in (0, 2, 4, 1, 3, 5):
        compare(published, oracle, 'departure', i, 20)
    compare(published, oracle, 'arrival', 9, 20)
    assert published.used == 5
    # DPDRF uses the exact unrounded target, incumbent differences, and no queue.
    dp = experiment.DPDRF(F(10), [1, 1, 1])
    experiment.execute(dp, (1., 'departure', 0, 1))
    assert dp.used == dp.reference == 10 and dp.incumbent_changes == 2
    assert dp.departure_resets == 1
    dp.finish(2.)
    failed = experiment.DPDRF(F('1.999'), [1])
    experiment.execute(failed, (1., 'arrival', 1, 5))
    assert failed.failed and failed.users == {0: (1, 1)} and failed.used == 1
    assert failed.finish(10.)['observed_duration'] == 1
    root = Path(__file__).resolve().parent.parent
    helper = experiment.load_module(root / 'matched-pdrf-pilot/run_matched.py', 'validation_helpers')
    engine = helper.load_engine(root / 'failure-time-extension/run_dynamic.py')
    static, _, _, pairs = engine.load_inputs(root / 'capacity-buffer-pilot/results', F('1.999'))
    demands = [max(d) for d in pairs]
    capacity = F('1.999') * len(demands) * max(demands)
    dp = experiment.DPDRF(capacity, demands)
    # Independently recompute PDRF from dominant shares and the subcycle sum.
    shares = [F(d, capacity) for d in demands]
    pivot = max(shares)
    scaled_sum = sum(pivot / ds * d for ds, d in zip(shares, demands))
    k = capacity / scaled_sum
    direct = [int(k * pivot / ds) for ds in shares]
    assert direct == [g for _, g in dp.users.values()] and k == F('1.999')
    phases = (.6123, .78125, .9137)
    algorithms = [experiment.Published(capacity, demands, theta) for theta in phases]
    oracles = [ExactOracle(capacity, theta) for theta in phases]
    for oracle in oracles:
        for i in range(len(demands)):
            oracle.step('arrival', i)
    for event in itertools.islice(helper.event_stream(engine, static, pairs, 0,
                 20261123, 200., 1., 100.), 2000):
        t, kind, user_id, pair = event
        for published, oracle in zip(algorithms, oracles):
            compare(published, oracle, kind, user_id, max(pair))
        experiment.execute(dp, (t, kind, user_id, max(pair)))
        dp.audit()
    print('Passed: continuous allocations and below-one-task service; exact oracle '
          'threshold/reset decisions and feasibility; quarter-share guarantee; '
          'empty/restart; exact one-resource subcycle formula; DPDRF survivor '
          'changes, positivity, and failure without candidate application.')


if __name__ == '__main__':
    main()
