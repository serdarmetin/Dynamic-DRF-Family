# scheduler_plain_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_plain_dpdrf.c)

Registers plain DPDRF using the same base allocation and newcomer-admission logic as DPDRF, with the extra-task pass disabled.

**Input/output:** No independent input or output; selected by the `plain` workload policy.

**Connections:** Uses the DPDRF implementation in `scheduler_dpdrf.c` and the callback interface in `scheduler_internal.h`.
