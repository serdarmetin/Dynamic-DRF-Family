# Experimental pilots

These pilots helped shape the study’s allocation policies, parameter choices, and timing methodology. Each pilot folder contains its own documentation and saved files.

| Pilot | Purpose and findings |
|---|---|
| [Capacity buffer](capacity-buffer/README.md) | How capacity and rounding residues determine the initial buffer; examination of the lower and upper boundaries of the one-pivot-task interval. |
| [Low-buffer recomputation](low-buffer-recomputation/README.md) | Initial arrival-triggered DPDRF operation; helped identify the need to restore allocations after departures. |
| [Failure-time extension](failure-time-extension/README.md) | Continued one low-buffer trajectory to look for the first service-guarantee failure. The run reached its wall-clock limit without one. |
| [Matched PDRF](matched-pdrf/README.md) | Compared retained-level admissions and departure-trigger variants against fresh PDRF on identical workloads. |
| [Departure trigger](departure-trigger/README.md) | Introduction of the 10% relative utilisation-drop trigger to replenish allocations after departures. This tested the mechanism, not the optimality of 10%. |
| [Buffer estimation](buffer-estimation/README.md) | Estimation of buffer requirements from fluctuations in arrivals' allocations and departures' releases. |
| [Reserve search](reserve-search/README.md) | Initial comparison of extension reserve levels using cutoff-based newcomer allocations. |
| [Reserve refinement](reserve-refinement/README.md) | Finer reserve comparisons and regressions; informed the representative 7.5% reserve choice while retaining reserve size as a use-case-dependent parameter. |
| [Capacity sensitivity](capacity-sensitivity/README.md) | Comparison of initial subcycle multipliers 1.001, 1.5 and 1.999; informed the historical baseline choice of 1.5. |
| [Timing pilot](timing-pilot/README.md) | Matched timing replays and checks of the breakdown of waiting time. |

The [benchmark run index](../runs/README.md) covers the later comparative experiments.

The [historical archive](../../obsoloted-trajectories/README.md) contains superseded experiments.

Pilot-specific scripts are stored with their studies. See the [shared Python implementation](../../implementations/simulated%20timing/python/README.md) for reference code and archive tools. Some runners also use the allocation engine in the failure-time extension.
