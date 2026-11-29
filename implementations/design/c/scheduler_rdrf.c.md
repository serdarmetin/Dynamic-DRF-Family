# scheduler_rdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_rdrf.c) · [Header](../../c/scheduler_rdrf.h)

A complete RDRF program. It owns the event loop, measurement accounting, minimum-share heap, blocked-user handling and the newcomer admission reset rule.

**Input/output:** Reads the fixed workload format and writes JSON lines. The policy is fixed to RDRF; normal controller runs omit optional state snapshots.

**Connections:** Uses only `scheduler_rdrf.h` and the C standard library plus `libm`. Its shared mechanics are intentionally repeated in the other scheduler programs.
