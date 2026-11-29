# scheduler_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_dpdrf.c) · [Header](../../c/scheduler_dpdrf.h)

A complete DPDRF program. It owns the event loop, measurement accounting, candidate calculation, direct newcomer admission, departure-drop trigger, reserve-controlled extra-task allocation and `main`.

**Input/output:** Reads the fixed workload format and writes JSON lines. The reserve input selects the 0% or 7.5% buffer run; the executable is fixed to DPDRF.

**Connections:** Uses only `scheduler_dpdrf.h` and the C standard library plus `libm`. Its shared mechanics are intentionally repeated in the other scheduler programs.
