# DPDRF with measured scheduler time

This directory contains the C scheduler and timing controller used for DPDRF. The scheduler accepts a configurable reserve, including the 0% and 7.5% settings used in the manuscript.

From this directory on Linux, build the scheduler and run the example workload.

```sh
make
python3 run_c.py example-workload.json
```

The example emits JSONL records with resource use, scheduler timings, and per-user service. The [6 December archive](../../../obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md) contains the earlier comparator implementations and benchmark reproductions.
