# Utilization: literature and industry context

Checked 22 November 2026. **Commercial background, separate from the paper's matched scientific comparisons.** The synthetic values below refer to the dated departure-trigger pilot. Current results are in the [first sweep](../experiments/incremental-drf-pilot/sweep-batch-01/README.md).

## What is measured

DPDRF reports the time average of allocated declared resources divided by fixed pool capacity. In the 22 November long-run 10% departure-trigger pilot, the two resource values are **85.62% and 78.46%**. It serves **99.9098% of arrivals without full recomputation**, with approximately **1,065 events per full recomputation**. These are observations from one synthetic workload and one censored trajectory, not production measurements. See the [experiment overview](../experiments/README.md) for the matched comparison and data.

We assume that each allocated task continuously utilizes resources according to its user-declared Leontief demand vector. Reported utilization therefore represents modeled consumption under this assumption; discrepancies between declared demands and actual consumption are outside the model, and hardware consumption is not measured from task execution traces.

For industry comparisons, distinguish three quantities:

| Quantity | Numerator and denominator | Relevance |
|---|---|---|
| Allocation occupancy | Assigned declared resources / total pool capacity | DPDRF's present metric. |
| Packing density | Allocated cores / core capacity on nonempty machines | Similar allocation numerator, but a different denominator and a placement problem. |
| Actual consumption | Measured busy CPU or used memory / physical capacity | Requires workload activity beyond declared resource assignments. |

The two synthetic resources are not calibrated hardware CPU and memory measurements. A comparison to either named hardware resource is contextual.

## Published reference points

| Source | Reported observation | Interpretation for DPDRF |
|---|---|---|
| Hadary et al., **Protean**, OSDI 2020, Sections 6.3 and Figure 16 | The paper distinguishes whole-fleet allocated-core utilization from packing density on nonempty machines. Its headline 85–90% concerns packing density; Table 5 reports 86.3% for the three-bucket configuration. | The closest allocation-oriented reference here. Our 85.62% is in a similar numerical range, while 78.46% is lower; this is not a matched ranking. |
| Barroso, Hölzle, and Ranganathan, **The Data Center as a Computer**, 2026 edition, Section 9.3.2.1; data from 2024 | A three-month sample covering 11% of Google's internal fleet averages about 50% actual CPU utilization; sampled GCE customer zones average 33.5%. | Recent consumption context, not a denominator-equivalent baseline for allocation occupancy. |
| Tirmazi et al., **Borg: the Next Generation**, EuroSys 2020, Sections 4 and 4.1; May 2019 traces | Requested allocations exceed physical capacity through overcommitment; production-tier CPU consumption is around 30% of its allocated amount and memory around 65%. | Allocation and consumption can diverge substantially. Their ratios should not be transferred to our synthetic workload. |
| Google **SRE Book**, capacity planning and saturation guidance | Plan for failure capacity and establish service capacity by load testing; many services degrade before 100% utilization. | Operational targets depend on workload and reliability requirements. A spare-capacity percentage is not, by itself, evidence of inefficiency. |

Protean also describes maintaining buffers for in-cluster scale-out and failures. That supports the operational rationale for spare capacity; its buffers serve different guarantees from our arrival buffer. Its 2020 observations are historical reference points, not claims about Azure's current fleet.

## Where the present result stands

The pilot supports a **promising allocation-efficiency result**: it assigns roughly 79–86% of the aggregate pool while most arrivals avoid a full allocation. The percentages are not obviously outside useful operating ranges. They do not yet establish parity with a production allocator, superiority over measured server utilization, or reduced runtime overhead.

Production allocators also handle machine-level fragmentation, placement constraints, heterogeneous hardware, failure reserves, and service objectives. Our aggregate-capacity model does not measure those costs. Our user fairness rule and unbounded-above task eligibility also differ from fixed-size VM placement. Consequently, neither the industry numbers nor their remaining headroom supply a direct performance gap for DPDRF.

An [initial matched synthetic comparison with fresh static PDRF](../experiments/matched-pdrf-pilot/README.md) is now available, using identical declared demands, capacities, and event traces. It reports recomputation costs and task changes alongside utilization; broader workload replication remains open. Comparisons with measured hardware consumption must account for the distinction above.

## Sources

1. Hadary et al. (2020), [Protean: VM Allocation Service at Scale — paper](https://www.microsoft.com/en-us/research/uploads/prod/2020/10/ProteanCR.pdf), particularly Section 6.3, Table 5, and Figure 16. [Publisher/author page](https://www.microsoft.com/en-us/research/publication/protean-vm-allocation-service-at-scale/).
2. Barroso, Hölzle, and Ranganathan (2026), [Energy and Sustainability](https://doi.org/10.1007/978-3-031-99489-0_9), Section 9.3.2.1. First online 28 December 2025; observations refer to 2024.
3. Tirmazi et al. (2020), [Borg: the Next Generation — paper](https://storage.googleapis.com/gweb-research2023-media/pubtools/pdf/5bf4ebfbf98ead7f6ee1552860fab88e75a5ed7e.pdf), Sections 4 and 4.1. [Google Research page](https://research.google/pubs/borg-the-next-generation/).
4. Google SRE Book, [Production Services Best Practices](https://sre.google/sre-book/service-best-practices/) and [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/), capacity planning and saturation discussions.
