# scheduler_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_dpdrf.c) · [Header](../../c/scheduler_dpdrf.h)

Implements DPDRF full allocation, direct newcomer admission, the departure-drop trigger, reserve-controlled extra-task allocation, and program `main`.

**Input/output:** Reads the common workload format and writes JSON lines. Its reserve input selects the 0% or 7.5% buffer run; the executable is fixed to DPDRF.

**Connections:** Calls generic exact-arithmetic, pool, capacity, and accounting helpers declared in `scheduler_internal.h`.