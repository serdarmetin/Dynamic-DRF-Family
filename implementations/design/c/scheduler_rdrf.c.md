# scheduler_rdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_rdrf.c)

Registers resetting DRF. It shares DRF heap scheduling and triggers a release-all reset when an arriving user's first task cannot fit outside an ongoing fill.

**Input/output:** No independent input or output; the policy is selected by the workload header.

**Connections:** Uses shared DRF operations in `scheduler_drf.c` and the callback interface in `scheduler_internal.h`.
