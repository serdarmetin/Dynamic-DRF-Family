# check.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/check.py)

Checks whether C and Python produce the same results on small predefined cases.

**Input:** Cases stored in the script, `dpdrf` or `dpdrf-sanitize`, and the Python scheduling reference.

**Output:** Check results on standard output; no results file is written automatically.

**Connections:** Uses `run_c.py` to invoke C and `scheduling_reference.py` to obtain reference results.
