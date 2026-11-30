# scheduler.c

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/scheduler.c)

Contains the common event clock, input parsing, accounting, output and dispatch loop. It contains no allocation policy. Each executable compiles this source with exactly one policy source; that source provides the policy callbacks and its own `main`.

**Connections:** Uses the shared state and callback declarations in `scheduler_internal.h`.
