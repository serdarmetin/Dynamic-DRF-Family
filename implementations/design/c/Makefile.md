# Makefile

[Overall structure](../README.md) · [Source file](../../c/Makefile)

Builds three executables by linking the shared event engine with exactly one algorithm source at a time.

**Input:** `scheduler.c`, one of the three scheduler sources and its header, the C compiler, and GMP. Check targets also use `check.py` and the Python reference.

**Output:** `nrdrf`, `rdrf`, and `dpdrf`, plus matching sanitizer builds.

**Connections:** `run_experiment.py` invokes the three programs; the check target compares them with the Python reference.