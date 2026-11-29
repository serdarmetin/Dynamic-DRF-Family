# scheduler_nrdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_nrdrf.c) · [Header](../../c/scheduler_nrdrf.h)

Implements non-resetting DRF as a self-contained policy module. It retains incumbents' allocations and includes its own heap fill, step, blocked-user reconsideration, and reset-completion operations.

**Input/output:** No independent input or output; the shared engine selects the policy from the workload header.

**Connections:** Uses only the common event-engine state and generic accounting helpers declared in `scheduler_internal.h`.
