# DPDRF model

## Temporal setting

The cluster has fixed capacities \(R_r\). User \(i\) is active from arrival \(a_i\) until departure \(b_i\). While active, the user has unlimited tasks with a fixed per-task demand vector \(d_i\). Each task has dominant share \(ds_i=\max_r d_{ir}/R_r\). A departure releases the user's entire allocation. Allocations are constant between events.

## Allocation rule

1. Initialize with a full PDRF allocation. Store its common target \(h\), each active user's task count \(g_i\), and the residual capacity vector.
2. When user \(i\) arrives, compute \(g_i=\lfloor h/ds_i\rfloor\). If \(g_i d_{ir}\) fits in the residual capacity for every resource \(r\), assign those tasks, subtract their demands from the residual, and keep incumbent task counts and \(h\).
3. If the proposed allocation does not fit, run PDRF for all active users, including the newcomer. Replace \(h\) and update the residual capacity and task counts.
4. When a user departs, add their allocated resources to the residual and remove the user from the active set. Keep \(h\) and all remaining allocations. The first allocation requires initialization if no target exists yet.

Apply a full recomputation by changing each user's count by \(\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}\), with an old count of zero for the newcomer. Release tasks where counts decrease, then start tasks where counts increase. Retained tasks can continue undisturbed in the pooled-capacity model.

## Pointwise fairness

When a full PDRF allocation uses \(g_i=\lfloor h/ds_i\rfloor\), arrivals and departures preserve this relation until the next full allocation. With \(q_i=g_i ds_i\), we have \(h-ds_i<q_i\le h\). Thus each active user is less than one of their own tasks' dominant share behind the largest allocated dominant share. The target can change at each full allocation. Fairness is evaluated within each allocation interval.

## Evaluation

- **Arrival and departure scenarios.** Use arrival times and session durations to generate an event trace. Poisson arrivals and independent exponential durations are a proposed baseline. To study duration variability, reuse arrival times and hold mean duration fixed while varying its distribution.
- **Rolling utilization.** For each resource, divide allocated capacity by total capacity and average over a rolling time window, weighting each allocation by the time it was in force.
- **Use of residual capacity.** Record the fraction of arrivals assigned a positive task count from residual capacity and the amount of each resource they consume. Count zero-task arrivals separately. Treat residual capacity as one pool.
- **Recomputation cost.** Record the frequency and computation time of full allocations. A comparison with fresh PDRF at every event can use the same trace.
- **Applying allocations.** Count task starts and stops separately. At initialization the number of starts equals the full assignment. For each subsequent full recomputation, count \(\sum_i|\Delta g_i|\) task operations across active users, including the newcomer. Report mean starts, stops, and total operations per subsequent full recomputation. Exclude initialization, arrivals handled from residual capacity, and departures from this average. Report it as unavailable if there are no subsequent full recomputations.
