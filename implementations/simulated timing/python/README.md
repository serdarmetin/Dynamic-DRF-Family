# Python reference and shared utilities

[Software design: overall structure and file descriptions](../../code-documentation/README.md).

This directory contains the Python reference code used to check the C implementation, plus a utility for assembling saved raw-data archives.

| File | Purpose |
|---|---|
| `scheduling_reference.py` | Reference scheduling policies and simulated event handling; accepts workloads and action costs from its caller, with no timing measurements or standalone runs. |
| `run_comparison.py` | Shared user-service accounting, incremental DRF reference and module-loading helpers. Its historical command-line comparison entry point is retained. |
| `run_extended.py` | Extended DPDRF reference shared by historical pilots and checks; retains its historical command-line entry point. |
| `legacy_python_calibration.py` | Measures five Python reference operation costs and adaptively validates linear interpolation at population midpoints. It does not measure C scheduling costs. |
| `check_scheduling.py` | Small reference scheduling checks; does not launch a workload sweep. |
| `assemble_raw.py` | Joins saved archive parts and verifies their hashes. Specify the archive directory with `--results`. |

The adaptive timing calibration can be run with:

\`\`\`sh
cd "implementations/simulated timing/python"
python3 legacy_python_calibration.py --output calibration.json
\`\`\`

It measures endpoint costs, tests interpolated population midpoints, and adds a midpoint as a knot when any operation exceeds the configured relative-error tolerance. The default tolerance is 5\%; use \`--tolerance\` to change it. Output contains both the knot table and the separate validation measurements.

The C comparison check remains at [C comparison check](../c/check.py) and imports the reference from this directory. Pilot-specific scripts are beside their reports under [`pilots/`](../../../experiments/pilots/README.md). Earlier comparison runners and result sets are retained under [`obsoloted-trajectories/incremental-drf/`](../../../obsoloted-trajectories/incremental-drf/README.md).

The existing C validation record describes the checks performed before this layout change; its source hashes remain historical provenance. This reorganisation does not claim new test, benchmark or experiment results.
