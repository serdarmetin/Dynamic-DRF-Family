# run_extended.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/run_extended.py)

Provides the extended DPDRF reference used by historical pilots and checks. It also retains an older command-line comparison runner.

**Input:** When imported: demands, capacities and events supplied by callers. The historical runner reads the saved capacity-buffer inputs.

**Output:** When imported: allocation state and observations. The historical runner writes `users.csv`, `events.csv.gz`, `full_allocations.csv` and `summary.json` in its output directory.

**Connections:** Uses `run_comparison.py` for shared helpers and service accounting. Its default historical output directory is `obsoloted-trajectories/incremental-drf/extended-results/`.
