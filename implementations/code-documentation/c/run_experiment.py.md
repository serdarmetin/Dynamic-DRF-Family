# run_experiment.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/run_experiment.py)

Builds one matched workload from the repository's existing static demand/capacity inputs and event generator, then invokes NRDRF, RDRF, and DPDRF with 0% and 7.5% reserve. All four invocations receive the same workload for each run; supplied inputs are assumed valid.

**Input:** Static results, arrival/departure rates, horizon, capacity scale, seed, and optional C timing-calibration JSON.

**Output:** A `manifest.json`, one `workload.json` per run, and four separate JSONL scheduler outputs per run.

**Connections:** Reuses `run_matched.py` and `run_dynamic.py` to generate capacities, initial demands, and the exogenous trace; calls the executables through `run_c.py`.