# scheduler_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_dpdrf.c) · [Header](../../c/scheduler_dpdrf.h)

Implements extended DPDRF as a self-contained policy module: full allocation, direct newcomer admission, departure-drop recomputation, and the one-pass reserve-controlled extra-task allocation.

**Input/output:** No independent input or output; the shared engine supplies events and the configured reserve.

**Connections:** Uses generic exact-arithmetic, pool, capacity, and accounting helpers from `scheduler_internal.h`.
