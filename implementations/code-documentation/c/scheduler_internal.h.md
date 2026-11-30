# scheduler_internal.h

[Overall structure](../README.md) · [Header](../../simulated%20timing/c/scheduler_internal.h)

Declares the shared event-engine state, common records and `SchedulerOps` callback interface. Each algorithm-specific header includes it and declares that program's policy descriptor.

**Purpose:** Allows the event simulation and measurement code to be compiled once per executable without duplicating it in every algorithm source. It does not select or implement an allocation policy.
