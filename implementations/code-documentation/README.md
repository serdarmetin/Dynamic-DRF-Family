# DPDRF software design

## 1. Overall structure

The experiment flow is: a Python controller generates one workload, runs the NRDRF and RDRF executables and runs DPDRF with two reserve values, then saves four separate JSONL outputs. A separate Python analysis script reads those files and writes tables and plots.

Each file below has its own description page, including its purpose, input/output filenames and connections to other components. Each algorithm source has its own policy and `main`; `scheduler.c` supplies common event simulation and accounting and is compiled into each executable. See the [scheduler function guide](scheduler.md) for descriptions of its functions.

<table>
<thead>
<tr><th>Component</th><th>File description</th></tr>
</thead>
<tbody>
<tr><td rowspan="12" valign="top">C workflow</td><td><a href="c/scheduler.c.md"><code>scheduler.c</code></a></td></tr>
<tr><td><a href="c/scheduler_internal.h.md"><code>scheduler_internal.h</code></a></td></tr>
<tr><td><a href="c/scheduler_nrdrf.c.md"><code>scheduler_nrdrf.c</code></a></td></tr>
<tr><td><a href="c/scheduler_nrdrf.h.md"><code>scheduler_nrdrf.h</code></a></td></tr>
<tr><td><a href="c/scheduler_rdrf.c.md"><code>scheduler_rdrf.c</code></a></td></tr>
<tr><td><a href="c/scheduler_rdrf.h.md"><code>scheduler_rdrf.h</code></a></td></tr>
<tr><td><a href="c/scheduler_dpdrf.c.md"><code>scheduler_dpdrf.c</code></a></td></tr>
<tr><td><a href="c/scheduler_dpdrf.h.md"><code>scheduler_dpdrf.h</code></a></td></tr>
<tr><td><a href="c/run_c.py.md"><code>run_c.py</code></a></td></tr>
<tr><td><a href="c/run_experiment.py.md"><code>run_experiment.py</code></a></td></tr>
<tr><td><a href="c/analyse_results.py.md"><code>analyse_results.py</code></a></td></tr>
<tr><td><a href="c/example-workload.json.md"><code>example-workload.json</code></a></td></tr>
<tr><td rowspan="3" valign="top">Build and checks</td><td><a href="c/Makefile.md"><code>Makefile</code></a></td></tr>
<tr><td><a href="c/check.py.md"><code>check.py</code></a></td></tr>
<tr><td><a href="python/check_scheduling.py.md"><code>check_scheduling.py</code></a></td></tr>
<tr><td rowspan="3" valign="top">Python reference</td><td><a href="python/scheduling_reference.py.md"><code>scheduling_reference.py</code></a></td></tr>
<tr><td><a href="python/run_comparison.py.md"><code>run_comparison.py</code></a></td></tr>
<tr><td><a href="python/run_extended.py.md"><code>run_extended.py</code></a></td></tr>
<tr><td valign="top">Raw-data archive assembly</td><td><a href="python/assemble_raw.py.md"><code>assemble_raw.py</code></a></td></tr>
<tr><td rowspan="3" valign="top">Historical experiments</td><td><a href="historical/run_sweep_batch.py.md"><code>run_sweep_batch.py</code></a></td></tr>
<tr><td><a href="historical/analyse_sweep_batch.py.md"><code>analyse_sweep_batch.py</code></a></td></tr>
<tr><td><a href="historical/plot_sweep_service.py.md"><code>plot_sweep_service.py</code></a></td></tr>
<tr><td valign="top">Historical Python timing</td><td><a href="python/legacy_python_calibration.py.md"><code>legacy_python_calibration.py</code></a></td></tr>
</tbody>
</table>

The controller writes fixed workload and result filenames under its output directory; the analysis script writes its tables and figures in an `analysis` subdirectory. Pilot-specific code and results are indexed under [pilots](../../experiments/pilots/README.md); superseded experiments are indexed under [obsoloted-trajectories](../../obsoloted-trajectories/README.md).
