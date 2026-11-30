# Makefile

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/Makefile)

Builds three independent executables. Each combines `scheduler.c` with exactly one algorithm source and its header. The common event engine contains no scheduling policy. GMP is not required.

**Input:** The C sources, the C compiler and `libm`. Check targets also use `check.py` and the Python reference.

**Output:** `nrdrf`, `rdrf` and `dpdrf`, plus matching sanitizer builds.

**Connections:** `run_experiment.py` invokes each executable separately; the check target compares them with the Python reference.
