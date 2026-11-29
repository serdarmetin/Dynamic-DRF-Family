# Makefile

[Overall structure](../README.md) · [Source file](../../c/Makefile)

Builds the C executable and provides commands for checking it.

**Input:** The shared engine, all four standalone scheduler modules and headers, the C compiler, and GMP. Check targets also use `check.py` and the Python reference.

**Output:** `dpdrf`, or `dpdrf-sanitize` for the sanitizer build. Check results are printed.

**Connections:** Builds the executable used by `run_c.py` and invokes the C/Python comparison checks.
