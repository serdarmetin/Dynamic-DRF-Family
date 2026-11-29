# analyse_sweep_batch.py

[Overall structure](../README.md) · [Source file](../../../obsoloted-trajectories/incremental-drf/analyse_sweep_batch.py)

Reads the earlier sweep's saved results and produces summary statistics, tables and plots.

**Input:** `protocol.json` and each case's `summary.json`, `validation.json`, `calibration.json`, `full_allocations.json.gz` and `users.csv.gz`.

**Output:** `comparison.csv`, `calibration_comparison.csv`, `paired_effects.csv`, `summary.json`, `utilization_regions.png`, `controller_regions.png`, `README.md`, `validation.json`, `raw_outputs.zip`, archive parts and `raw_archive_manifest.json`.

**Connections:** Postprocesses saved historical results; it does not run allocation experiments.
