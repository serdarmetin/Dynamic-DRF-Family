# scheduler_dpdrf.c

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/scheduler_dpdrf.c) · [Header](../../simulated%20timing/c/scheduler_dpdrf.h)

Implements DPDRF policy callbacks: full allocation, direct newcomer admission, departure-drop trigger, and reserve-controlled extra-task allocation. It also defines the DPDRF callback table and the program's `main`.

**Input/output:** The reserve input selects the 0% or 7.5% buffer run.

**Connections:** Compiled with `scheduler.c`, which provides shared event simulation, input/output and accounting.
