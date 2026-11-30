# run_c.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/c/run_c.py)

Encodes one generated workload in the C parser's fixed field order, invokes the executable corresponding to its policy, and parses the resulting JSON lines for use by the controller. Capacities are floored to integer resource units; the reserve is sent as a numerator/denominator pair and parsed into `long double`. It assumes the supplied workload is valid.

**Input:** A workload dictionary containing capacities, initial demands, trace, calibration, horizon, reserve, and policy.

**Output:** Parsed records from the selected executable. The controller writes those records to separate files.

**Connections:** Used by `run_experiment.py`; invokes one of `nrdrf`, `rdrf`, or `dpdrf`.