# plot_sweep_service.py

[Overall structure](../README.md) · [Source file](../../../obsoloted-trajectories/incremental-drf/plot_sweep_service.py)

Reads saved per-user results and produces service-distribution scatterplots.

**Input:** Each case's `users.csv.gz` from the earlier sweep.

**Output:** Under `service-scatterplots/`: `{metric}-{timing}-capacity-{capacity}.png`, `README.md` and `validation.json`. The metric is `average` or `accumulated`.

**Connections:** Plots historical observations. It does not run scheduling policies or generate workloads.
