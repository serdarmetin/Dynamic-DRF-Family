# run_comparison.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/run_comparison.py)

Provides shared service accounting, the incremental DRF reference, and helpers used by other Python scripts. It also retains an older command-line comparison runner.

**Input:** When imported: state and observations supplied by callers. The historical runner reads `experiments/pilots/capacity-buffer/results/summary.json` and `demands_and_ratios.csv`, plus command-line settings.

**Output:** When imported: values returned to callers. The historical runner writes `users.csv`, `paired_users.csv`, `events.csv.gz` and `summary.json` in the chosen output directory.

**Connections:** Supports `scheduling_reference.py`, `run_extended.py`, and historical experiment scripts. Its retained runner is not the new C experiment workflow.
