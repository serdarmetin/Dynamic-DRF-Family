# Parameter-development pilots

This folder contains the pilot studies that helped shape the experimental parameters. It documents how the choices developed before the final comparative experiments. Each study has its own folder; its internal data and result structure is retained.

| Pilot | What it informed |
|---|---|
| [Capacity buffer](capacity-buffer/README.md) | How capacity and rounding residues determine the initial buffer; examination of the lower and upper boundaries of the one-pivot-task interval. |
| [Low-buffer recomputation](low-buffer-recomputation/README.md) | Initial arrival-triggered DPDRF operation; helped identify the need to restore allocations after departures. |
| [Matched PDRF](matched-pdrf/README.md) | Compared retained-level admissions and departure-trigger variants against fresh PDRF on identical workloads. |
| [Departure trigger](departure-trigger/README.md) | Introduction of the 10% relative utilisation-drop trigger to replenish allocations after departures. This tested the mechanism, not the optimality of 10%. |
| [Buffer estimation](buffer-estimation/README.md) | Estimation of buffer requirements from fluctuations in arrivals' allocations and departures' releases. |
| [Reserve search](reserve-search/README.md) | Initial comparison of extension reserve levels using cutoff-based newcomer allocations. |
| [Reserve refinement](reserve-refinement/README.md) | Finer reserve comparisons and regressions; informed the representative 7.5% reserve choice while retaining reserve size as a use-case-dependent parameter. |
| [Capacity sensitivity](capacity-sensitivity/README.md) | Comparison of initial subcycle multipliers 1.001, 1.5 and 1.999; informed the historical baseline choice of 1.5. |

These studies explain the origin of parameter choices; they do not establish that the choices are universally optimal. The revised C experiment settings and the proposed buffer-linked departure trigger remain to be agreed and tested.

Superseded or backtracked experimental paths belong in [obsoloted-trajectories](../obsoloted-trajectories/README.md); comparative experiment reports are indexed under [experiments](../experiments/README.md).

Pilot-specific runners, checks and analysis scripts are now in their respective pilot folders. Shared Python reference code and archive assembly are under [`implementations/python/`](../implementations/simulated%20timing/python/README.md). Some historical runners also use the earlier helpers retained in `experiments/`. Historical numerical records and archive contents are unchanged.
