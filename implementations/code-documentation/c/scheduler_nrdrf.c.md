# scheduler_nrdrf.c

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/scheduler_nrdrf.c) · [Header](../../simulated%20timing/c/scheduler_nrdrf.h)

Implements NRDRF policy callbacks: reset, newcomer admission, minimum-share heap fill, and blocked-user reconsideration. It also defines the NRDRF callback table and the program's `main`.

**Connections:** Compiled with `scheduler.c`, which provides shared event simulation, input/output and accounting.
