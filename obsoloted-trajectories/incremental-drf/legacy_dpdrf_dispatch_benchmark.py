"""Historical DPDRF dispatch microbenchmark; retained for audit only.

This benchmark is erroneous as a proxy for runtime dispatch cost. It
recomputes engine.weight() inside the timed loop, whereas the simulator
computes and stores a user's weight before dispatch. It also omits parts
of the runtime admission handler. Do not use its measurements for
calibration or interpolation. The corrected calibration precomputes the
(weight, demand) inputs before starting the timer.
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
