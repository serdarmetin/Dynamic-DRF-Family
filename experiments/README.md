# Experiment index

**29 November 2026: experimental redesign pending.** The current [model](../DPDRF-model.md) and [roadmap](../ROADMAP.md) supersede earlier experiment plans. The unwanted departure-drop reset has been removed from Python DRF. The [C policies and event engine](../implementations/c/README.md) match corrected Python on 140 deterministic fixtures; timing coverage and native C calibration remain pending before new comparisons. The one-minute setting is removed from the revised design. Arrival-rate and mean-session-duration effects will be measured separately under an agreed protocol.

Existing results below are historical records. They retain their original parameters and source versions; their comparative conclusions must be reassessed after correction. No experiments, workload replays, or timing benchmarks start without explicit confirmation.

## Historical comparison results

| Report | Scope |
|---|---|
| [Session-duration pilot](incremental-drf-pilot/duration-heterogeneity-results/README.md) | Exponential baseline versus 80/20 short/long mixture at fixed overall mean; 64 trials, two capacity scales, post-warmup and type-specific service/censoring tables. |
| [Complete four-policy sweep](incremental-drf-pilot/unreserved-sweep-results/README.md) | All spreads, capacities, repetitions and timing conditions; 216 policy trials, 108 aggregate cells and four-policy service plots. |
| [First sweep batch](incremental-drf-pilot/sweep-batch-01/README.md) | Three demand spreads × three capacity scales × two replicate blocks; three policies and zero/finite scheduler timing. Main comparison tables and validation. |
| [Four-policy scatterplots](incremental-drf-pilot/unreserved-sweep-results/SCATTERPLOTS.md) | Session-average and accumulated service; matched completed cohorts, equal user weights and zero service retained. |

![Four-policy operating-region map](incremental-drf-pilot/unreserved-sweep-results/utilization_regions.png)

The archived baseline used $k_0=1.5$, a nominal 7.5% extension reserve, and the 10% relative departure-drop trigger in the earlier implementation. The intended corrected DRF comparator has no such departure reset. Parameter choices for the new independent sweeps remain to be agreed. The reserve constrains extension extras; it is not an exact rolling-buffer target. See the model and report for measurement and timing conventions.

## Supporting experiments

These reports explain design choices and calibration; retain their original workloads and horizons.

| Report | Purpose |
|---|---|
| [Initial unreserved catch-up](incremental-drf-pilot/unreserved-catchup-results/README.md) | First 12 zero-reserve trials, reused in the complete sweep. |
| [Three-policy timing pilot](incremental-drf-pilot/timing-nonreset-results/README.md) | Non-resetting DRF added to the fixed-pool timing comparison at 1×/2×/4× capacity. |
| [Capacity-scaled timing pilot](incremental-drf-pilot/timing-capacity-results/README.md) | Task-assignment cost versus capacity, using fixed demands/traces. |
| [Initial timing pilot](incremental-drf-pilot/timing-aware-results/README.md) | Events continue while the scheduler computes. |
| [Capacity selection](incremental-drf-pilot/capacity-sensitivity-results/README.md) | Near-minimum service-guarantee failures and selection of baseline $k_0=1.5$. |
| [Reserve trade-off regressions](incremental-drf-pilot/reserve-refinement-results/README.md) | Utilization, CPU and separate start/stop curves across six reserve settings. Reserve trade-off evidence under the historical protocol. |

## Historical development

These records are retained for provenance and reproduction, not as current instructions or additional roadmaps. Older nearest-rounded arrivals, nearest-arrival unreserved extension, $k_0=1.999$ and duration-weighted service statistics must be read under their original definitions.

| Report | Historical question |
|---|---|
| [Capacity-to-buffer calibration](capacity-buffer-pilot/README.md) | Rounding residues as capacity varies. |
| [Original dynamic pilot](low-buffer-recomputation-pilot/README.md) | Arrival-triggered plain DPDRF. |
| [Extended failure-time observation](failure-time-extension/README.md) | A longer observation of the original trajectory. |
| [Departure-trigger pilot](utilization-trigger-pilot/README.md) | Adding the 10% relative utilization-drop trigger. |
| [Fresh-PDRF diagnostic](matched-pdrf-pilot/README.md) | Buffered admissions versus full plain PDRF at each event. |
| [Continuous weighted-fairness screen](continuous-weighted-pilot/README.md) | Separate one-resource continuous comparison. |
| [Original incremental-DRF pilot](incremental-drf-pilot/README.md) | Plain DPDRF versus non-preemptive incremental DRF. |
| [Initial extension pilot](incremental-drf-pilot/extended-results/README.md) | Nearest-rounded arrivals and the discarded unreserved variant. |
| [Early reserve search](incremental-drf-pilot/reserve-search-results/README.md) | Cutoff arrivals at three reserve settings. |
| [Empirical buffer estimate](incremental-drf-pilot/buffer-estimate.md) | Descriptive inflow excursions under saved plain-policy traces. |
| [25 November checkpoint](../docs/checkpoint-2026-11-25.md) | Dated decisions and interpretation before the present comparison. |

Large event counts from one trajectory are not independent workload repetitions. Historical wall-clock execution caps are distinct from reproducible simulated horizons.

## Historical reproduction and validation

Reports specify workloads, calibration, source commands and hashes. Large raw files are stored in verified split ZIP archives. For example:

```bash
python experiments/incremental-drf-pilot/assemble_raw.py --results experiments/incremental-drf-pilot/sweep-batch-01
python -m zipfile -e experiments/incremental-drf-pilot/sweep-batch-01/raw_outputs.zip experiments/incremental-drf-pilot/sweep-batch-01
python experiments/incremental-drf-pilot/plot_sweep_service.py
```

Assembly, extraction and plotting use saved data; they do not run allocation experiments. Keep sibling directories when reproducing reports that reuse earlier traces or calibrations. Use fresh output directories for new simulations.

Historical validation commands (execute only after agreeing their scope):

```bash
python analysis/validate_departure_equations.py
python experiments/incremental-drf-pilot/validate_timed.py
```

Recorded runs used Python 3.12.14; plotting dependencies are in [requirements-plots.txt](../requirements-plots.txt).

