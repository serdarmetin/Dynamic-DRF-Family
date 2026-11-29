# scheduler_internal.h

[Overall structure](../README.md) · [Source file](../../c/scheduler_internal.h)

Defines shared scheduler state, event/action types, the policy callback interface, and declarations for common engine operations. It is an internal interface for the C implementation.

**Input/output:** No runtime input or output.

**Connections:** Included by `scheduler.c` and the scheduler modules to share the event engine's state and helper functions.
