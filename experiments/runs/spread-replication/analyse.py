#!/usr/bin/env python3
"""Summarise the paired spread replication and its seven 4x contrasts."""
import argparse
import csv
from itertools import product
import json
from math import comb
import statistics as stats
from pathlib import Path

from run import BLOCKS, CAPACITIES, POLICIES, SPREADS


def sign_test(values):
    positive = sum(x > 0 for x in values)
    negative = sum(x < 0 for x in values)
    n = positive + negative
    p = min(1, 2 * sum(comb(n, k) for k in range(min(positive, negative) + 1)) / 2**n)
    return dict(positive=positive, negative=negative, ties=len(values) - n, p=p)


def holm(tests):
    previous = 0
    for k, test in enumerate(sorted(tests, key=lambda x: x["p"])):
        previous = max(previous, min(1, (len(tests) - k) * test["p"]))
        test["holm_p"] = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    with args.results.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    policies = [policy for policy, *_ in POLICIES]
    keyed = {(int(r["block"]), r["spread"], int(r["capacity"]), r["policy"]): r for r in rows}
    assert len(rows) == len(keyed) and set(keyed) == set(product(BLOCKS, SPREADS, CAPACITIES, policies))

    def values(spread, capacity, policy, field):
        return [float(keyed[block, spread, capacity, policy][field]) for block in BLOCKS]

    capacity_rows = []
    spread_rows = []
    for capacity, policy in product(CAPACITIES, policies):
        pooled = {field: [float(r[field]) for r in rows
                          if int(r["capacity"]) == capacity and r["policy"] == policy and r[field]]
                  for field in ("cpu_pct", "memory_pct", "scheduler_ms", "stops", "wait_us",
                                "share_p05_pct", "unserved")}
        capacity_rows.append(dict(capacity=capacity, policy=policy,
                                  **{f: stats.mean(pooled[f]) for f in ("cpu_pct", "memory_pct")},
                                  **{f: stats.median(pooled[f]) if pooled[f] else None
                                     for f in ("scheduler_ms", "stops", "wait_us", "share_p05_pct")},
                                  unserved=int(sum(pooled["unserved"]))))
        for spread in SPREADS:
            spread_rows.append(dict(capacity=capacity, spread=spread, policy=policy,
                                    **{f: stats.median(values(spread, capacity, policy, f))
                                       for f in ("scheduler_ms", "stops")}))

    primary = []
    delta = {}
    relative = {}
    for policy in policies:
        lo = values(SPREADS[0], 4, policy, "stops")
        hi = values(SPREADS[-1], 4, policy, "stops")
        delta[policy] = [b - a for a, b in zip(lo, hi)]
        # Adding one defines the relative contrast even for a zero stop count.
        relative[policy] = [(b + 1) / (a + 1) for a, b in zip(lo, hi)]
        primary.append(dict(policy=policy, contrast="high minus low",
                            median_change=stats.median(delta[policy]),
                            median_ratio=stats.median(relative[policy]),
                            **sign_test(delta[policy])))
    for policy in policies[1:]:
        change = [a - b for a, b in zip(relative[policy], relative["target"])]
        primary.append(dict(policy=policy, contrast="ratio minus catch-up ratio",
                            median_change=stats.median(change), **sign_test(change)))
    holm(primary)
    output = dict(capacity=capacity_rows, spread=spread_rows, primary=primary)
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
