# scheduler_rdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_rdrf.c) · [Header](../../c/scheduler_rdrf.h)

Implements resetting DRF as a self-contained policy module. It includes its own heap fill and scheduling operations, and triggers a release-all reset when a newcomer cannot receive its first task outside an ongoing fill.

**Input/output:** No independent input or output; the shared engine selects the policy from the workload header.

**Connections:** Uses only the common event-engine state and generic accounting helpers declared in `scheduler_internal.h`.
