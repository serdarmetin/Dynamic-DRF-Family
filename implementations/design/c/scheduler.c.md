# scheduler.c

[Overall structure](../README.md) · [Source file](../../c/scheduler.c)

Runs DPDRF and both DRF scheduling simulations, handles arrivals and departures, and records service and resource utilisation.

**Input:** Workload text on standard input, normally supplied by `run_c.py`; no fixed input filename.

**Output:** JSON lines on standard output. They can be saved as `observations.jsonl` by redirection; this filename is user-chosen.

**Connections:** Receives the workload from `run_c.py`; its results are used for checks and later analysis.
