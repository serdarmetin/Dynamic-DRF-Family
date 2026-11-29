# DPDRF software design

## 1. Overall structure

The intended experiment flow is: Python prepares and saves the workload; the C scheduler processes that workload; Python analyses the saved observations and produces tables and plots. The stages run separately. The dedicated preparation and analysis scripts for the redesigned C experiments are still to be defined.

Each file below has its own description page, including its purpose, input/output filenames and connections to other components. Function breakdowns and data structures will be added separately, one file at a time.

| Component | File description |
|---|---|
| C workflow | [`scheduler.c`](c/scheduler.c.md) |
| C workflow | [`run_c.py`](c/run_c.py.md) |
| C workflow | [`example-workload.json`](c/example-workload.json.md) |
| Build and checks | [`Makefile`](c/Makefile.md) |
| Build and checks | [`check.py`](c/check.py.md) |
| Python reference | [`scheduling_reference.py`](python/scheduling_reference.py.md) |
| Python reference | [`run_comparison.py`](python/run_comparison.py.md) |
| Python reference | [`run_extended.py`](python/run_extended.py.md) |
| Historical helper | [`legacy_python_calibration.py`](python/legacy_python_calibration.py.md) |
| Build and checks | [`check_scheduling.py`](python/check_scheduling.py.md) |
| Saved-data utility | [`assemble_raw.py`](python/assemble_raw.py.md) |
| Historical experiments | [`run_sweep_batch.py`](historical/run_sweep_batch.py.md) |
| Historical experiments | [`analyse_sweep_batch.py`](historical/analyse_sweep_batch.py.md) |
| Historical experiments | [`plot_sweep_service.py`](historical/plot_sweep_service.py.md) |

`workload.json` and `observations.jsonl` are example user-chosen names. Fixed filenames are identified in each file's page. Pilot-specific code and results are indexed under [pilots](../../pilots/README.md); superseded experiments are indexed under [obsoloted-trajectories](../../obsoloted-trajectories/README.md).
