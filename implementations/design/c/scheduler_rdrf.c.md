# scheduler_rdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_rdrf.c) · [Header](../../c/scheduler_rdrf.h)

Implements RDRF, including its minimum-share heap fill, newcomer admission reset rule, step completion, blocked-user reconsideration, policy table, and program `main`.

**Input/output:** Reads the common workload format and writes JSON lines. The input contains no algorithm selector; this executable is fixed to RDRF.

**Connections:** Calls the generic event engine and accounting helpers declared in `scheduler_internal.h`.