# legacy_python_calibration.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/legacy_python_calibration.py)

Retains the old Python timing helper for historical experiment runners.

**Input:** Demands, capacities and an allocation engine supplied by the caller.

**Output:** Timing values returned to the caller; no files of its own.

**Connections:** Not used to measure C scheduling costs. Importing the file performs no measurements; calling its calibration routine is a benchmark.
