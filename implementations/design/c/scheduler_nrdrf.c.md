# scheduler_nrdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_nrdrf.c)

Registers the non-resetting DRF policy. Arrivals join the existing minimum-share heap, preserving incumbent allocations.

**Input/output:** No independent input or output; the policy is selected by the workload header.

**Connections:** Uses shared DRF operations in `scheduler_drf.c` and the callback interface in `scheduler_internal.h`.
