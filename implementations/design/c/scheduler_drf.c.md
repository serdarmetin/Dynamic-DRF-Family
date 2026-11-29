# scheduler_drf.c

[Overall structure](../README.md) · [Source file](../../c/scheduler_drf.c)

Implements the DRF operations shared by non-resetting and resetting DRF: release-all full reallocation, heap admission, one-task scheduling steps, blocked-user reconsideration after departures, and reset completion.

**Input/output:** No independent input or output; operates on the shared engine state.

**Connections:** Used by `scheduler_nrdrf.c` and `scheduler_rdrf.c`; relies on shared heap, capacity, event, and accounting helpers.
