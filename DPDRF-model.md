# DPDRF model

# 1. Within-partition operation

Assume the partition can allocate at least one full round of subcycle iteration and every admitted user receives at least one task. A proposed allocation of zero tasks does not satisfy this service assumption.

## Temporal setting

The cluster has fixed capacities $R_r$. User $i$ is active from arrival $a_i$ until departure $b_i$. While active, user $i$ specifies their Leontief constraints through a fixed per-task demand vector $d_i$. The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under the cluster's finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated. Each task has dominant share $ds_i=\max_r d_{ir}/R_r$. A departure releases the user's entire allocation. Allocations are constant between events.

## Allocation rule

1. Initialize with a full PDRF allocation. Store its common target $h$, each active user's task count $g_i$, and the residual capacity vector.
2. When user $i$ arrives, compute $g_i=\lfloor h/ds_i\rfloor$. If $g_i\ge 1$ and $g_i d_{ir}$ fits in the residual capacity for every resource $r$, assign those tasks, subtract their demands from the residual, and keep incumbent task counts and $h$.
3. If the proposed task count is zero or the allocation does not fit, try to run PDRF for all active users, including the newcomer. Replace $h$ and update the residual capacity and task counts.
4. When a user departs, add their allocated resources to the residual and remove the user from the active set. Keep $h$ and all remaining allocations. The first allocation requires initialization if no target exists yet.

Apply a full recomputation by changing each user's count by $\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}$, with an old count of zero for the newcomer. Release tasks where counts decrease, then start tasks where counts increase. Retained tasks can continue undisturbed in the pooled-capacity model.

## Pointwise fairness

When a full PDRF allocation uses $g_i=\lfloor h/ds_i\rfloor$, arrivals and departures preserve this relation until the next full allocation. With $q_i=g_i ds_i$, we have $h-ds_i<q_i\le h$. Thus each active user is less than one of their own tasks' dominant share behind the largest allocated dominant share. The target can change at each full allocation. Fairness is evaluated within each allocation interval.

## Evaluation

- **Arrival and departure scenarios.** Use arrival times and session durations to generate an event trace. Poisson arrivals and independent exponential durations are a proposed baseline. To study duration variability, reuse arrival times and hold mean duration fixed while varying its distribution.
- **Rolling utilization.** For each resource, divide allocated capacity by total capacity and average over a rolling time window, weighting each allocation by the time it was in force.
- **Use of residual capacity.** Record the fraction of arrivals assigned a positive task count from residual capacity and the amount of each resource they consume. Count zero-task arrivals separately. Measure the use of each partition’s residual capacity and of the shared pool while it exists.
- **Recomputation cost.** Record the frequency and computation time of full allocations. A comparison with fresh PDRF at every event can use the same trace.
- **Applying allocations.** Count task starts and stops separately. At initialization the number of starts equals the full assignment. For each subsequent full recomputation, count $\sum_i|\Delta g_i|$ task operations across active users, including the newcomer. Report mean starts, stops, and total operations per subsequent full recomputation. Exclude initialization, arrivals handled from residual capacity, and departures from this average. Report it as unavailable if there are no subsequent full recomputations.

# 2. Preliminary partitioning and capacity allocation

## Partition configuration and service minimum

Group users into logical partitions by fixed intervals of cluster-wide dominant share $ds_i=\max_r d_{ir}/R_r$. Use this normalization within every partition. Choose the number and boundaries at initialization and revisit them only during explicit reconfiguration. The highest interval covers larger demands, including newcomers above the current global maximum. Users stay in their designated partition. Logical partitions can share physical machines.

For a nonempty partition $c$, let $ds_c^{\ast}=\max_{i\in c}ds_i$. Its first full subcycle requires:

$F_{cr}=\sum_{i\in c}\left\lfloor\frac{ds_c^{\ast}}{ds_i}\right\rfloor d_{ir}.$

This is the cost of one task per user plus the extra tasks required by the subcycle. The extra task count increases at integer thresholds of $ds_c^{\ast}/ds_i$. If the largest share is less than twice the smallest, the first subcycle gives exactly one task per user. Use this sensitivity to guide interval selection and test candidate boundaries by checking $\sum_c F_{cr}\le R_r$ for each resource. One full subcycle is a minimum, and partitions can receive capacity for more.

## Iterative initialization

Start with one partition containing all current users. Let $D=ds^{\ast}$ for this initialization. Test the single partition first. If necessary, repeatedly bisect every interval, producing candidate counts $C=1,2,4,8,\ldots$ over $[0,D]$. Assign each user to exactly one interval, including users on boundaries, and include $D$ in the highest interval. Empty intervals have zero first-subcycle cost and take no part in the upper-level allocation.

For each candidate configuration:

1. Compute $F_c$ for each nonempty partition.
2. Check $\sum_c F_{cr}\le R_r$ for every resource $r$.
3. If the check passes, allocate partition budgets using Extended PDRF as described below.
4. Accept the configuration only if the resulting budgets support at least one full subcycle for every nonempty partition. If either the feasibility check or capacity allocation fails, take another bisection iteration and repeat.

Each split preserves existing boundaries. A child partition's maximum dominant share cannot exceed its parent's, so each user's first-subcycle task count can only stay the same or decrease. Consequently the total first-subcycle requirement is componentwise nonincreasing under refinement. Success of the Extended PDRF budget allocation still requires its own check at each iteration.

After initialization, keep the accepted boundaries fixed during ordinary operation and global budget rebalancing. Extend the highest interval upward to accommodate future demands. Revisit boundaries during explicit reconfiguration. A stopping rule for repeated refinements that do not separate additional distinct dominant shares remains to be specified.

## Assigning partition budgets

Treat each nonempty partition as one upper-level participant whose demand vector is its first-subcycle total $F_c=(F_{cr})_r$. Run Extended PDRF over the total cluster capacities to obtain the partition budgets $B_c$. Its heuristic aims to make the upper-level allocation tight.

Verify that $B_{cr}\ge F_{cr}$ for every nonempty partition and resource. If this condition fails, refine the partitioning and repeat both the feasibility check and upper-level allocation. The exact Extended PDRF variant and heuristic need to be specified for implementation.

Within each resulting budget, run ordinary PDRF. Its residual capacity provides room for arrivals and is replenished by departures.

The likely upper-level mechanism is Weighted Extended PDRF. Derive its partition weights from the intended individual-user fairness criterion, validate the weighted allocation model, and assess how the extension's heuristic affects its fairness guarantees. This mechanism remains a design candidate pending that analysis.

## Fairness of the nested allocation

Pointwise dominant-share parity within a partition follows from its common target. Global parity between individual users in different partitions requires separate analysis. Equal subcycle counts favor partitions with larger $ds_c^{\ast}$ in the continuous abstraction. Upper-level unweighted dominant-share fairness also treats a partition as one participant regardless of its user count.

### Example produced by iterative initialization

Take one resource with capacity $100$, twenty users demanding $1$ unit per task, and one user demanding $10$. The single partition's first subcycle costs $20(10)+10=210$, so it fails. The first bisection at dominant share $0.05$ separates the groups. Their first-subcycle totals are $F_a=20$ and $F_b=10$, costing $30$ jointly.

At the upper level, unweighted full-subcycle PDRF assigns one copy of $F_a$ and two copies of $F_b$ per subcycle, costing $40$. Two full subcycles give budgets $40$ and $40$, leaving $20$. Ordinary PDRF within these budgets gives each small-demand user two tasks, with dominant share $0.02$, and the large-demand user four tasks, with dominant share $0.40$.

An extension that retains these allocations and only adds capacity cannot eliminate the disparity. Even assigning all remaining capacity to $a$ gives at most three tasks per small-demand user, while the large-demand user retains at least four. The ratio of individual dominant shares is at least $0.40/0.03=40/3$. Both partitions meet the service minimum, so this configuration passes initialization under the stated full-subcycle variant and an additive extension. Exact output depends on the chosen heuristic.

For comparison, global continuous DRF gives each of the twenty-one users dominant share $1/21$. The earlier example with one user demanding $1$ and ten demanding $2$ had a feasible global first subcycle of cost $22$, so it would stay unpartitioned and was unsuitable as a counterexample to initialization.

### Weights that recover global DRF in the continuous model

For this derivation, allow fractional tasks and fractional subcycles at both levels, use fixed cluster-wide dominant shares, and fill from zero until a resource saturates. Set aside the first-subcycle service constraint and the extension heuristic during this continuous comparison.

Define
```math
T_{cr}=\sum_{i\in c}\frac{d_{ir}}{ds_i},
\qquad
\widetilde F_{cr}=ds_c^{\ast}T_{cr},
\qquad
\widetilde D_c=\max_r\frac{\widetilde F_{cr}}{R_r}.

```

The tilde distinguishes the continuous first-subcycle vector from the integer vector $F_c$ defined earlier. At a common individual dominant-share level $q$, partition $c$ uses $qT_{cr}$ units of resource $r$.

Use the weighted convention that partition $c$'s allocated dominant share divided by $w_c$ is equal across partitions. If this common value is $H$ and $y_c$ is its number of continuous subcycles, then
```math
y_c\widetilde D_c=Hw_c,
\qquad
q_c=y_cds_c^{\ast}
=\frac{Hw_cds_c^{\ast}}{\widetilde D_c}.

```

Choosing
```math
w_c=\frac{\widetilde D_c}{ds_c^{\ast}}
=\max_r\frac{T_{cr}}{R_r}

```

gives $q_c=H$ for every partition. Its budget is exactly $B_{cr}=HT_{cr}$. Resource saturation therefore occurs at
```math
H=\min_{r:\,\sum_cT_{cr}>0}
\frac{R_r}{\sum_cT_{cr}}
=\min_{r:\,\sum_i d_{ir}/ds_i>0}
\frac{R_r}{\sum_i d_{ir}/ds_i}.

```

This is the common dominant-share level of global continuous DRF. Thus these weights recover the same individual continuous allocation for any fixed grouping under the stated assumptions.

With one resource, $d_{ir}/(R_rds_i)=1$, so the weight reduces to the user count $n_c$. More generally $w_c\le n_c$, with equality when all users share some dominant resource. Complementary demands can make it smaller. For two users with equal dominant shares and demands on separate resources, the weight is $1$, while two users demanding only the same resource have weight $2$. User count alone therefore does not generally recover global continuous fairness.

### Limits of the continuous result

The actual upper-level demand is $F_{cr}=\sum_i\lfloor ds_c^{\ast}/ds_i\rfloor d_{ir}$. Rounding can change its direction as well as its magnitude, so $F_c$ need not be proportional to $T_c$. For instance, with $R=(10,10)$ and users demanding $(3,1)$ and $(2,2)$, the integer first-subcycle vector is $(5,3)$, while the continuous vector is $(6,4)$.

Consequently the continuous proof does not establish exact fairness for the implemented nested scheme using $F_c$. We still need to analyze integer upper-level allocation, ordinary PDRF within the resulting budgets, the first-subcycle minimum, and the Extended PDRF heuristic. Appropriate discrete weights and discrepancy bounds remain open. Retaining budgets between rebalances also requires a temporal comparison.

The continuous algebra was checked with exact rational arithmetic on 200 generated multi-resource examples, alongside the counterexample arithmetic. These checks supplement the derivation.

## Arrivals, departures, and local reallocations

Use the designated partition's current target for an arriving user. If a positive task count fits, keep incumbent allocations and the target. If it cannot be served at that target, try a full local PDRF allocation that funds at least one subcycle for the enlarged demand set. Each partition recomputes independently. Departures leave released resources in the partition for future arrivals, and its baseline budget stays in force until a global rebalance.

Any remaining shared pool can temporarily subsidize arrivals and may shrink to zero. Capacity drawn for an arrival can remain with the partition for its next local reallocation. A newcomer stays in the designated partition, since placing the user in a higher interval can change later subcycle costs and give users with the same $ds_i$ different allocations.

## Global rebalance and capacity limits

A global rebalance redistributes the entire cluster capacity from scratch among the configured partitions using their current demand sets, including the newcomer. A global rebalance is triggered if the designated partition cannot serve the newcomer with at least one full subcycle for the enlarged demand set after local recomputation, including any available subsidy.

When a newcomer raises the global $ds^{\ast}$, it also raises the highest partition's $ds_c^{\ast}$. This adds the newcomer's task and can increase incumbent task counts in the first subcycle. If the highest partition is running more than one subcycle, try local recomputation. If it is running one, the proposed shortcut is to trigger a global rebalance directly. Unused budget can occasionally make a local allocation feasible even in the one-subcycle regime.

If the first-subcycle minima do not fit under the configured intervals, consider explicit reconfiguration. If $\sum_i d_{ir}>R_r$ for any resource, even one task per user is infeasible under pooled capacity, regardless of the partition boundaries. Admission or waiting policy under infeasibility remains open.

For fixed memberships, computing first-subcycle costs and running PDRF across partitions can take $O(nm)$ for $n$ users and $m$ resource types. Whether a complete rebalance matches that cost depends on the budget distribution heuristic.

# 3. Single-partition stochastic analysis

This analysis treats one partition with fixed capacities $B_r$, $m$ resource types, and dominant shares normalized by the fixed total system capacities $R_r$. Feasibility and positive service are supplied by the global capacity and placement assumptions. Interval boundaries are omitted from this unit analysis.

## Arrival and departure model

Arrivals form a Poisson process with rate $\lambda>0$. Each user's session is the time from arrival to departure and has an independent exponential duration with mean $\tau=1/\delta$, where $\delta>0$. Demand vectors are independent draws, independent of arrival times and session durations, and remain fixed throughout each session. Departures release the departing user's entire allocation.

## Integer demand generation

Use $d_{ir}$ for absolute integer per-task demands, $d_{ir}/R_r$ for normalized demands, and $ds_i=\max_r d_{ir}/R_r$. Choose the unique dominant resource $j$ with probability $1/m$. Assume $R_r\ge1$ in the chosen resource units.

Conditional on $j$, sample its positive integer demand $\ell$ with normal-shaped probabilities on the dominant-share scale,
```math
w_j(\ell)=
\frac{\exp[-(\ell/R_j-\mu_{ds})^2/(2\sigma_{ds}^2)]}
{\sum_{v=1}^{\lfloor R_j\rfloor}\exp[-(v/R_j-\mu_{ds})^2/(2\sigma_{ds}^2)]},
\qquad \ell=1,\ldots,\lfloor R_j\rfloor,
```
with $\sigma_{ds}>0$. Set $d_{ij}=\ell$ and $ds_i=\ell/R_j$. For every $r\ne j$, independently sample
```math
d_{ir}\sim\mathrm{Unif}\{0,\ldots,\lceil R_rds_i\rceil-1\}.
```
The strict inequality $d_{ir}<R_rds_i$ ensures a unique dominant resource.

The parameters $\mu_{ds}$ and $\sigma_{ds}$ control the distribution's center and spread. Discretization and restriction to feasible values change its actual mean and variance. The finite discrete model is the specification used in the sums below. A continuous normal density with negligible out-of-range probability can be used as an approximation, with its error assessed separately.

Let $\mathcal D$ be the finite support of generated vectors. With $M_r(x)=\lceil R_rx\rceil$, a vector $d$ with unique dominant resource $j$ has probability
```math
\pi(d)=\frac1m w_j(d_j)\prod_{r\ne j}\frac1{M_r(ds(d))}.
```
Each vector identifies its dominant resource uniquely, so these probabilities sum to one.

## Current state and fit probability

The state $S$ includes the active users and their demands and task counts, the current common target $h$, and residual capacities
```math
L_r=B_r-\sum_{i=1}^{n}g_i d_{ir}.
```
Between full allocations, $g_i=\lfloor h/ds_i\rfloor$. Here $h=kds^{\ast}$ when the last full allocation used $k$ subcycles. The newcomer task count is
```math
g(d;h)=\left\lfloor h/ds(d)\right\rfloor.
```
The analysis assumes this count is positive for arriving users. Its fit set and fit probability are
```math
A(h,L)=\{d\in\mathcal D:g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```
The positive-service premise must hold for the arrival distribution in the states to which these formulas are applied.

An arrival in $A(h,L)$ subtracts $g(d;h)d_r$ from $L_r$. A departure of user $i$ adds $g_i d_{ir}$. Both keep $h$ fixed. An arrival outside $A(h,L)$ triggers recomputation.

## Event probabilities and resource changes

With $n$ current users, the expected time to the next event is $1/(\lambda+n\delta)$. The next-event probabilities are
```math
\Pr(\text{arrival served from residual})=\frac{\lambda p(h,L)}{\lambda+n\delta},
```
```math
\Pr(\text{arrival triggering recomputation})=\frac{\lambda[1-p(h,L)]}{\lambda+n\delta},
\qquad
\Pr(\text{departure})=\frac{n\delta}{\lambda+n\delta}.
```
Thus the current recomputation intensity is $\lambda[1-p(h,L)]$.

The current expected residual change per unit time contributed by departures and arrivals served from residual is
```math
\delta(B_r-L_r)-\lambda\sum_{d\in A(h,L)}\pi(d)g(d;h)d_r.
```
Recomputation contributes an additional change to residual capacity. This expression accounts for ordinary events only.

## Expected time and utilization until recomputation

Let $S^{+d}$ denote the state after serving a newcomer of vector $d$ from residual capacity. Let $S^{-i}$ denote the state after user $i$ departs. Let $T(S)$ be the expected time to the next recomputation. Conditioning on the next event gives
```math
T(S)=
\frac{
1+\lambda\sum_{d\in A(h,L)}\pi(d)T(S^{+d})
+\delta\sum_{i=1}^{n}T(S^{-i})
}{\lambda+n\delta}.
```
An arrival triggering recomputation ends this waiting period and has zero continuation time. The full active user state is required because departing users release different resource vectors.

Let $Q_r(S)$ be expected accumulated utilization of resource $r$ until that recomputation. Since instantaneous utilization is $u_r(S)=1-L_r/B_r$,
```math
Q_r(S)=
\frac{
1-L_r/B_r+\lambda\sum_{d\in A(h,L)}\pi(d)Q_r(S^{+d})
+\delta\sum_{i=1}^{n}Q_r(S^{-i})
}{\lambda+n\delta}.
```
These are first-event equations for nonnegative expected quantities. Existence of finite solutions and their numerical evaluation remain to be established.

For a rolling window of duration $W$, with $s$ a dummy time variable,
```math
\bar u_r(t;W)=1-\frac1{WB_r}\int_{t-W}^{t}L_r(s)\,ds,
```
and its expectation is obtained by replacing $L_r(s)$ with $\mathbb E[L_r(s)]$. Computing these expectations requires the state evolution, including allocation resets.

Under an appropriate stationary or regenerative description with finite mean intervals, the ratio of expected accumulated utilization to expected interval duration gives time-weighted utilization. Successive recomputations can have different starting states, so their starting-state distribution must be accounted for.

## Remaining analysis

Evaluate the fit probabilities and the first-event equations, establish conditions for finite expected recomputation times, and derive expected starts and stops at recomputation. The computational budget of global rebalancing follows after the single-partition behavior is understood.
