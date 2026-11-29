# Per-user service scatterplots

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../../README.md).

These figures use only the saved sweep-batch-01 user records. Each point represents one completed session, with equal weight per user; both independent workload repetitions are pooled. Users with zero service are included. Sessions still active at the observation horizon are excluded from these completed-session comparisons. All three algorithms have exactly the same completed-user cohort within each condition.

Columns identify the algorithms; rows identify the reference demand-generation spread (0.05, 0.15, 0.25). This spread parameter is not the standard deviation of the capacity-normalized dominant shares. Every plot uses per-task dominant share on the horizontal axis. Limits are identical across algorithms, spreads and capacities for a given metric and timescale. The vertical axis is linear up to 1 and logarithmic above it.

Session-average service is the accumulated dominant-share service divided by session duration. Its dashed diagonal represents one task throughout the session. Accumulated service is reported in percentage-point seconds, converting the saved normalized-time integral using 1 or 60 seconds per time unit; it is not divided by duration. Longer sessions can therefore accumulate more service. These are complementary empirical views, not a temporal max-min theorem.

## 1-second mean session

### Capacity ×1

![Average service, 1-second mean session, capacity ×1](average-one_second-capacity-1.png)

![Accumulated service, 1-second mean session, capacity ×1](accumulated-one_second-capacity-1.png)

### Capacity ×2

![Average service, 1-second mean session, capacity ×2](average-one_second-capacity-2.png)

![Accumulated service, 1-second mean session, capacity ×2](accumulated-one_second-capacity-2.png)

### Capacity ×4

![Average service, 1-second mean session, capacity ×4](average-one_second-capacity-4.png)

![Accumulated service, 1-second mean session, capacity ×4](accumulated-one_second-capacity-4.png)

## 60-second mean session

### Capacity ×1

![Average service, 60-second mean session, capacity ×1](average-one_minute-capacity-1.png)

![Accumulated service, 60-second mean session, capacity ×1](accumulated-one_minute-capacity-1.png)

### Capacity ×2

![Average service, 60-second mean session, capacity ×2](average-one_minute-capacity-2.png)

![Accumulated service, 60-second mean session, capacity ×2](accumulated-one_minute-capacity-2.png)

### Capacity ×4

![Average service, 60-second mean session, capacity ×4](average-one_minute-capacity-4.png)

![Accumulated service, 60-second mean session, capacity ×4](accumulated-one_minute-capacity-4.png)

Reproduce with `python obsoloted-trajectories/incremental-drf/plot_sweep_service.py` after extracting the existing raw archive. This postprocessing command does not run experiments. Validation counts and cohort/integral checks are in [validation.json](validation.json).
