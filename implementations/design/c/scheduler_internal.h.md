# scheduler_internal.h

[Overall structure](../README.md) · [Source file](../../c/scheduler_internal.h)

Defines the engine state, event/action types, policy callback table, generic helper declarations, and `scheduler_main` interface used by the three executable programs.

**Input/output:** No runtime input or output.

**Connections:** Included by the shared event engine and the three algorithm headers. It contains no algorithm-specific allocation logic.