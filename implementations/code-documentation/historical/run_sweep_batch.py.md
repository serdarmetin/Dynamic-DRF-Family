# run_sweep_batch.py

[Overall structure](../README.md) · [Source file](../../../obsoloted-trajectories/incremental-drf/run_sweep_batch.py)

Prepares workloads and runs the earlier Python comparative sweep.

**Input:** Experiment settings stored in the script and shared Python helpers.

**Output:** `protocol.json`, `progress.json` and `summary.json`; workload folders with `demands.json` and `trace.json.gz`; case folders with `workload.json`, `calibration.json`, `users.csv.gz`, `full_allocations.json.gz`, `summary.json`, `validation.json`, and `failure.json` if a run fails.

**Connections:** Retained as historical code. Its workload-preparation role has not yet been separated into the new standalone C experiment workflow.
