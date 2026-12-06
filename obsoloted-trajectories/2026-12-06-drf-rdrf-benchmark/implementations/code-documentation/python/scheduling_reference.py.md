# scheduling_reference.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/scheduling_reference.py)

Provides the Python scheduling simulation used to check the C implementation.

**Input:** Workloads and simulated action costs supplied by the calling script; no input files of its own.

**Output:** Results returned to the caller; no output files of its own.

**Connections:** Uses the shared service-accounting code in `run_comparison.py`. It performs no timing measurements or standalone experiment runs.
