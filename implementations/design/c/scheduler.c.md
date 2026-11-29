# scheduler.c

[Overall structure](../README.md) · [Source file](../../c/scheduler.c)

Provides the shared event loop, finite scheduler clock, event queue, resource and service accounting, input validation, output records, and program entry point. It selects a scheduler callback table from the workload policy and delegates policy decisions to the corresponding scheduler module.

**Input:** Workload text on standard input, normally supplied by `run_c.py`; no fixed input filename.

**Output:** JSON lines on standard output. They can be saved as `observations.jsonl` by redirection; this filename is user-chosen.

**Connections:** Calls the policy modules through the interface in `scheduler_internal.h`; receives workloads from `run_c.py`; its results are used for checks and later analysis.
