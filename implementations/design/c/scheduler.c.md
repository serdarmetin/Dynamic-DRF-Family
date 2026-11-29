# scheduler.c

[Overall structure](../README.md) · [Source file](../../c/scheduler.c)

Provides the shared finite-computation event loop, workload parsing, controller clock, event queue, resource and service accounting, and output records. It reads the fixed whitespace input format without validating it. Capacities are integer resource units; native `long double` arithmetic handles shares, targets, and buffer calculations. It has no `main`; each algorithm source passes its policy table to `scheduler_main`.

**Input:** Valid fixed-order whitespace fields on standard input, supplied by `run_c.py`.

**Output:** JSON lines on standard output, including full-allocation records, optional state records, a summary, and per-user service records.

**Connections:** Compiled with exactly one policy source to produce each executable. Shared types and helpers are declared in `scheduler_internal.h`.