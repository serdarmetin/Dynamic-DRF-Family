# Arrival-rate seniority experiment

Two matched workload blocks compare a switch from 100 to 300 arrivals per second with a steady 300 arrivals per second. Each condition was run under DRF and rDRF on the EPYC execution environment. The filenames `nrdrf.jsonl.gz` and `rdrf.jsonl.gz` use the executable names and correspond to DRF and rDRF in the manuscript.

- [Rate switch](arrival-rate-switch/) contains the workloads, four raw traces, summary results, runner, and C source with allocation checkpoints.
- [Matched steady-rate control](arrival-rate-fixed-matched/) contains the corresponding workloads, four raw traces, summary results, runner, and [matched-cohort comparison](arrival-rate-fixed-matched/matched-cohorts.txt).

From this directory, replay the analysis of the saved traces with:

```sh
python3 arrival-rate-switch/analyse.py
python3 arrival-rate-fixed-matched/analyse.py
python3 arrival-rate-fixed-matched/compare.py
```

The runners accept the repository root as their argument. To repeat the measured runs, first build the checkpoint-enabled executables with `make -C arrival-rate-switch/build nrdrf rdrf`, then run the switch condition before the steady-rate control. Run in a separate copy to preserve the saved traces.
