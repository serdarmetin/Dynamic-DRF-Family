# analyse_results.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/analyse_results.py)

Reads the four JSONL outputs for each run and writes comparison tables plus plots of resource utilisation over time and user average shares.

**Input:** A controller output directory containing `manifest.json`, workload files, and the four named scheduler outputs.

**Output:** `summary.csv`, `users.csv`, one utilisation plot per run, and `average_share_by_algorithm.png` under the analysis directory.

**Connections:** Consumes the output created by `run_experiment.py`; requires Matplotlib for plots.