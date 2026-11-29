# scheduler_nrdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_nrdrf.c) · [Header](../../c/scheduler_nrdrf.h)

Implements NRDRF, including the minimum-share heap fill, step completion, blocked-user reconsideration, policy table, and program `main`.

**Input/output:** Reads the common workload format and writes JSON lines. The input contains no algorithm selector; this executable is fixed to NRDRF.

**Connections:** Calls the generic event engine and accounting helpers declared in `scheduler_internal.h`.