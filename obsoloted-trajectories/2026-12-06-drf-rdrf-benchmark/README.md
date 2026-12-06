# DRF and rDRF benchmark archive

**Superseded on 6 December 2026.** The 4 December manuscript compared DPDRF against non-resetting DRF and resetting DRF. The two policies represented different responses to a blocked newcomer, retaining existing allocations or releasing and rebuilding them.

The new double-heap DRF implementation grants or reclaims one task at a time and gives users awaiting first service priority. It provides a stronger benchmark for DPDRF because it can rebalance incumbent allocations without resetting the entire pool. The revised comparison therefore uses double-heap DRF and DPDRF at 0% and 7.5% reserve. The earlier comparisons are retained as development history and to support reproduction of the 4 December manuscript.

| Record | Contents |
| --- | --- |
| [Benchmark runs](experiments/runs/README.md) | Original full-timing, local-machine, duration and arrival-rate comparisons. |
| [Execution-environment results](experiments/runs/revised-execution-results/README.md) | Saved workloads and 220 trial outputs. |
| [Timing pilot](experiments/pilots/timing-pilot/README.md) | Pilot workloads and runner. |
| [Emulated timing](implementations/emulated%20timing/c/README.md) | C schedulers, controller, and Python support code used for measured timings. |
| [Simulated timing](implementations/simulated%20timing/c/README.md) | Earlier C and Python implementations. |
| [Software documentation](implementations/code-documentation/README.md) | Historical design and file-level documentation. |
| [Supporting documents](supporting-documents/INDEX.md) | Pre-transition model guide, derivations, literature notes, and project overviews. |
| [Calibration workflow](workflows/python-timing-calibration.yml) | The original workflow file, now stored in the archive. |

The archived trees preserve the original data, scripts, and recorded metadata. Some scripts and relative links assume the original repository layout. For reproduction, check out the [pre-archive repository snapshot](https://github.com/serdarmetin/Dynamic-Precomputed-Dominant-Resource-Fairness/tree/85b9c05cdcf39c7dedebebb1ad2d266aac3e40ea) and use its replay instructions. The [4 December submission source](../../manuscript/draft-04.12.2026/) is retained separately.
