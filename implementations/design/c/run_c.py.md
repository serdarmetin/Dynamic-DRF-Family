# run_c.py

[Overall structure](../README.md) · [Source file](../../c/run_c.py)

Encodes one generated workload, invokes the executable corresponding to its policy, and parses the resulting JSON lines for use by the controller.

**Input:** A workload dictionary containing capacities, initial demands, trace, calibration, horizon, reserve, and policy.

**Output:** Parsed records from the selected executable. The controller writes those records to separate files.

**Connections:** Used by `run_experiment.py`; invokes one of `nrdrf`, `rdrf`, or `dpdrf`.