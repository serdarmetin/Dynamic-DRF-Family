# scheduler_plain_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_plain_dpdrf.c) · [Header](../../c/scheduler_plain_dpdrf.h)

Implements plain DPDRF as a self-contained policy module. It contains its own base allocation and newcomer-admission logic and omits the extra-task pass.

**Input/output:** No independent input or output; the shared engine selects it with the `plain` workload policy.

**Connections:** Uses generic exact-arithmetic, pool, capacity, and accounting helpers from `scheduler_internal.h`.
