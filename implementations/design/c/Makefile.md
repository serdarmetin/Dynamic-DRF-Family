# Makefile

[Overall structure](../README.md) · [Source file](../../c/Makefile)

Builds each standalone C source directly into its own executable. The three builds do not link a shared scheduler or require GMP.

**Input:** One scheduler source and its algorithm-specific header, the C compiler, and `libm`. Check targets also use `check.py` and the Python reference.

**Output:** `nrdrf`, `rdrf`, and `dpdrf`, plus matching sanitizer builds.

**Connections:** `run_experiment.py` invokes the three programs; the check target compares them with the Python reference.
