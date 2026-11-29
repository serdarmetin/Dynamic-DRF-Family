# scheduler_dpdrf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_dpdrf.c)

Implements DPDRF full allocation, direct newcomer admission, and the relative departure-drop trigger. Its one-pass extension observes the configured reserve while adding an extra task to eligible users.

**Input/output:** No independent input or output; the shared engine supplies events and the reserve parameter.

**Connections:** Uses common exact-arithmetic, pool, capacity, and accounting helpers from `scheduler.c`. The reserve value is read from the workload.
