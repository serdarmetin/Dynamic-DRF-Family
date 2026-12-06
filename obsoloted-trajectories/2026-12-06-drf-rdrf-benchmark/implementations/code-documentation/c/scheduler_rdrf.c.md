# scheduler_rdrf.c

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/scheduler_rdrf.c) · [Header](../../simulated%20timing/c/scheduler_rdrf.h)

Implements RDRF policy callbacks: the minimum-share heap fill, newcomer admission reset rule, and blocked-user reconsideration. It also defines the RDRF callback table and the program's `main`.

**Connections:** Compiled with `scheduler.c`, which provides shared event simulation, input/output and accounting.
