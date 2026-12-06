# check_scheduling.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/check_scheduling.py)

Checks the Python scheduling reference on small predefined cases.

**Input:** Cases and artificial action costs stored in the script, plus the reference code; no workload files.

**Output:** Check results on standard output; no output file is written automatically.

**Connections:** Uses `scheduling_reference.py` and the shared reference helpers. It is separate from the C/Python comparison check in `implementations/simulated timing/c/check.py`.
