# run_c.py

[Overall structure](../README.md) · [Source file](../../c/run_c.py)

Connects saved experiment data to the C scheduler: reads the input, passes it to C, and returns its observations.

**Input:** A user-named JSON file such as `workload.json` or `example-workload.json`, and the executable `dpdrf`.

**Output:** JSON lines on standard output, for example redirected to a user-named `observations.jsonl`.

**Connections:** Calls the executable built from `scheduler.c`. It does not generate workloads or measure scheduling runtimes.
