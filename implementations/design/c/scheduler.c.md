# scheduler.c

[Overall structure](../README.md) · [Source file](../../c/scheduler.c)

Provides the shared finite-computation event loop, workload parsing, clock, queue, generic resource/service accounting, output records, and entry point. It selects one of the four policy operation tables and delegates policy decisions to that implementation.

**Input:** Workload text on standard input, normally supplied by `run_c.py`; no fixed input filename.

**Output:** JSON lines on standard output. They can be saved as `observations.jsonl` by redirection; this filename is user-chosen.

**Connections:** Includes each policy header to select its operation table. The policy implementations use common state and generic helpers from `scheduler_internal.h`.
