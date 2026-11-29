"""Historical DPDRF dispatch microbenchmark; retained for audit only.

This version includes dominant-share calculation, floor division, the
extra-allocation threshold, and a demand-capacity check. It is not a
faithful admission benchmark because that check compares the proposed
allocation with total capacity and ignores resources already occupied
by active users. The current calibration checks the proposal against
residual capacity. Do not use this archived version for calibration.
"""

import statistics
import time


def legacy_dpdrf_dispatch(engine, ratio, scaled_caps, users_at_size,
                          population, target, cutoff):
    samples = []

    for repetition in range(31):
        start = time.process_time_ns()

        for j in range(3000):
            demand = users_at_size[j % population]
            weight = engine.weight(demand, ratio)
            tasks = target.numerator // (target.denominator * weight)

            if cutoff is not None and tasks * weight <= cutoff:
                tasks += 1

            all(
                tasks * demand[r] <= int(scaled_caps[r])
                for r in range(2)
            )

        elapsed = (time.process_time_ns() - start) / 3e12

        if repetition:
            samples.append(elapsed)

    return statistics.median(samples)
