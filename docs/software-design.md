# DPDRF software design

## 1. Components and files

The overall flow is: Python prepares and saves the experiment data; the C scheduler reads those data and saves its results; Python analyses the results and produces tables and plots. These stages run separately.

| File | What it does |
|---|---|
| [`scheduler.c`](../implementations/c/scheduler.c) | Runs the scheduling simulation. It contains DPDRF and both DRF policies, handles arrivals and departures, and records allocations, service and resource utilisation. |
| [`run_c.py`](../implementations/c/run_c.py) | Connects the saved Python experiment data to the C scheduler: reads the input file, passes it to C, and receives the results. |
| [`example-workload.json`](../implementations/c/example-workload.json) | Provides a small example of the input data expected by `run_c.py`. |
| [`Makefile`](../implementations/c/Makefile) | Builds the C executable and provides commands for checking it. |
| [`check.py`](../implementations/c/check.py) | Checks whether C and Python produce the same results on small predefined cases. |
| [`run_timed.py`](../experiments/incremental-drf-pilot/run_timed.py) | Contains the Python scheduling simulation used as the reference for the C implementation. |
| [`run_sweep_batch.py`](../experiments/incremental-drf-pilot/run_sweep_batch.py) | Prepares workloads and runs comparisons for the earlier Python experiments. Its data-preparation role will need to be separated from experiment execution for the new C workflow. |
| [`analyse_sweep_batch.py`](../experiments/incremental-drf-pilot/analyse_sweep_batch.py) | Reads the earlier experiments' saved results and produces summary statistics and tables. |
| [`plot_sweep_service.py`](../experiments/incremental-drf-pilot/plot_sweep_service.py) | Reads saved per-user results and produces the service-distribution scatterplots. |

The preparation, analysis and plotting files listed above belong to the existing Python experiments. Their adaptation to the C workflow remains to be defined. The current C scheduler and its event handling are together in `scheduler.c`.
