# scheduler_nrdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_nrdrf.c) · [Header](../../c/scheduler_nrdrf.h)

A complete NRDRF program. It owns the event loop, measurement accounting, reset/fill behavior, minimum-share heap, blocked-user handling and `main`.

**Input/output:** Reads the fixed workload format and writes JSON lines. The policy is fixed to NRDRF; normal controller runs omit optional state snapshots.

**Connections:** Uses only `scheduler_nrdrf.h` and the C standard library plus `libm`. Its shared mechanics are intentionally repeated in the other scheduler programs.
