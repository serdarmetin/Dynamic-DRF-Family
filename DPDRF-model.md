# DPDRF model

# Global objectives and scope

The primary objective is to use the capacity left unallocated by PDRF as a buffer for arrivals. A newcomer can receive the allocation implied by the current target without changing incumbent allocations. Departures replenish the buffer. Full PDRF recomputation is needed when the newcomer cannot be served under the current allocation. The intended benefit is fewer recomputations and fewer task starts and stops, while retaining PDRF's fast allocation mechanism.

The core contribution is a standalone dynamic model for a single resource pool. Section 1 describes this operation; it also applies inside each partition if the optional partitioned extension is used. For the standalone model, assume sufficient capacity to run at least one full subcycle iteration and guarantee positive service. Addressing that capacity requirement through partitioning is a separate extension, rather than a prerequisite for developing the core model.

Fairness is evaluated within allocation intervals. The model does not promise compensation for past allocations or fairness accumulated across successive full recomputations. Its primary evaluation compares dynamic operation with fresh static PDRF allocations on the same event trace. Rolling utilization, recomputation cost, and the task changes needed to apply allocations are central outcomes. Residual capacity has a useful buffering role; the objective is to characterize the utilization and computational trade-off.

For the partitioned extension, pursue two complementary fairness arguments:

- **Fairness at the two levels.** State the upper-level guarantees among partitions under the chosen weighting policy, together with the within-partition guarantees among users. This defines a hierarchical fairness claim. The applicable PDRF results must be matched to the actual weighted and extended mechanisms; per-level guarantees alone do not establish equivalence to unpartitioned individual DRF.
- **Comparison with unpartitioned DRF.** Retain the discrete discrepancy bounds and nesting investigations as an additional quantitative argument. These bounds depend on the demand configuration and can allow growing task discrepancies. Their tightness and useful operating ranges remain open. Sharpening them is not a prerequisite for the standalone dynamic model.

Partitioning remains preliminary. If its complexity or fairness trade-offs prove unattractive, the single-pool model remains a complete research direction under its explicit minimum-capacity assumption. The next work is organized in the roadmap at the end of this document.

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

This is the cost of the first integer task assignments, consisting of one task per user plus any extra tasks required by the subcycle. The extra task count increases at integer thresholds of $ds_c^{\ast}/ds_i$. If the largest share is less than twice the smallest, the first subcycle gives exactly one task per user. Use this sensitivity to guide interval selection and test candidate boundaries by checking $\sum_c F_{cr}\le R_r$ for each resource. One full subcycle is a minimum, and partitions can receive capacity for more.

## Iterative initialization

Start with one partition containing all current users. Let $D=ds^{\ast}$ for this initialization. Test the single partition first. If necessary, repeatedly bisect every interval, producing candidate counts $C=1,2,4,8,\ldots$ over $[0,D]$. Assign each user to exactly one interval, including users on boundaries, and include $D$ in the highest interval. Empty intervals have zero first-subcycle cost and take no part in the upper-level allocation.

For each candidate configuration:

1. Compute $F_c$ for each nonempty partition.
2. Check $\sum_c F_{cr}\le R_r$ for every resource $r$.
3. If the check passes, allocate partition budgets using Extended PDRF as described below.
4. Accept the configuration only if every nonempty partition's resulting budget passes the scaled-demand check $k_c\ge1$, equivalently $B_{cr}\ge S_{cr}$ for every resource, as defined below. If either the preliminary feasibility check or capacity allocation fails, take another bisection iteration and repeat.

Each split preserves existing boundaries. A child partition's maximum dominant share cannot exceed its parent's, so each user's first-subcycle task count can only stay the same or decrease. Consequently the total first-subcycle requirement is componentwise nonincreasing under refinement. Success of the Extended PDRF budget allocation still requires its own check at each iteration.

After initialization, keep the accepted boundaries fixed during ordinary operation and global budget rebalancing. Extend the highest interval upward to accommodate future demands. Revisit boundaries during explicit reconfiguration. A stopping rule for repeated refinements that do not separate additional distinct dominant shares remains to be specified.

## Assigning partition budgets

The upper-level participants are the nonempty partitions, with integer first-subcycle demand vectors $F_c(1)$. Here $F_{cr}(1)$ is the quantity previously denoted $F_{cr}$. Use Weighted Extended PDRF with the correction policy

```math
D_c=\max_r\frac{F_{cr}(1)}{R_r},
\qquad D^{\ast}=\max_cD_c,
\qquad w_c=\frac{D_c}{ds_c^{\ast}}.
```

Scale the upper-level demand vectors and calculate the upper-level multiplier without flooring it:

```math
\widehat F_{cr}=w_c\frac{D^{\ast}}{D_c}F_{cr}(1)
=\frac{D^{\ast}}{ds_c^{\ast}}F_{cr}(1),
\qquad
K=\min_{r:\,\sum_c\widehat F_{cr}>0}\frac{R_r}{\sum_c\widehat F_{cr}}.
```

Let $H=KD^{\ast}$. The base allocation assigns

```math
y_c=\left\lfloor Kw_c\frac{D^{\ast}}{D_c}\right\rfloor
=\left\lfloor\frac{H}{ds_c^{\ast}}\right\rfloor
```

copies of $F_c(1)$ to partition $c$.

The extension sorts the base allocations in ascending order of allocated dominant share and visits each partition once. If one additional copy of its demand vector fits in every residual resource, grant it and update the residual. Thus $z_c\in\{0,1\}$ and

```math
B_{cr}=(y_c+z_c)F_{cr}(1).
```

The exact sorting key under weighted allocation and the tie policy remain implementation details to settle. The bounds below hold for any such ordering, provided this is a single additive pass with componentwise feasibility checks. The heuristic is motivated by the ordinary PDRF discrepancy lower bound of minus one task relative to DRF. At the upper level that task is a whole partition demand vector, so individual-user discrepancy requires the nested analysis below.

## Scaled-demand local allocation and service check

For each partition calculate

```math
S_{cr}=\sum_{i\in c}\frac{ds_c^{\ast}}{ds_i}d_{ir},
\qquad
k_c=\min_{r:S_{cr}>0}\frac{B_{cr}}{S_{cr}},
\qquad
p_i=\left\lfloor k_c\frac{ds_c^{\ast}}{ds_i}\right\rfloor.
```

Keep $k_c$ unrounded. Floor only the final user task count. These allocations satisfy

```math
\sum_{i\in c}p_i d_{ir}\le k_cS_{cr}\le B_{cr}.
```

The exact cost of using a given subcycle multiplier $k$ is

```math
F_{cr}(k)=\sum_{i\in c}
\left\lfloor k\frac{ds_c^{\ast}}{ds_i}\right\rfloor d_{ir}.
```

The upper-level vector remains $F_c(1)$, and local $k_c$ is computed from $S_c$ and the assigned budget. Multiplying $F_c(1)$ by an upper-level copy count does not imply that the same count can be used directly as the local multiplier.

Under this rounding order, the one-full-subcycle regime is $k_c\ge1$, equivalently $B_{cr}\ge S_{cr}$ for every resource. Use this check after upper-level allocation in initialization and reconfiguration. A budget covering $F_c(1)$ establishes feasibility of those first integer task counts, but can be insufficient for this scaled-demand calculation to return $k_c\ge1$.

Set $g_i=p_i$ as the current task counts after full local allocation in the operational notation. Departures and subsequent arrivals then follow Section 1. Local residual capacity is $L_{cr}=B_{cr}-\sum_{i\in c}p_i d_{ir}\ge0$ and serves as the arrival buffer.

## Fairness benchmark and nested discrepancy

Compare the nested task allocation with global greedy DRF on the same users and total capacities. Use discrepancy $p_i-g_i$, where within this comparison $p_i$ is the nested allocation and $g_i$ is the benchmark DRF allocation. Positive discrepancy is overallocation relative to DRF. The target is bounded discrepancy of acceptable magnitude. Residual capacity is assessed alongside its dynamic use as a buffer.

### Unweighted example produced by initialization

Take one resource with capacity $100$, twenty users demanding $1$ unit per task, and one demanding $10$. The single partition's integer first subcycle costs $210$, so it fails. Bisection at dominant share $0.05$ separates the groups, with first-subcycle totals $F_a(1)=20$ and $F_b(1)=10$.

For illustration, unweighted upper-level PDRF scales these totals to $20$ and $20$, giving $K=2.5$. Flooring only the final upper-level task counts gives $y_a=2$ and $y_b=5$, hence budgets $40$ and $50$. Of the remaining $10$, an extra copy of $F_a(1)$ cannot fit, while one of $F_b(1)$ can. The one-pass extension gives final budgets $40$ and $60$.

Local PDRF gives two tasks per small-demand user and six to the large-demand user, with individual dominant shares $0.02$ and $0.60$. Both partitions pass the scaled-demand one-subcycle service check. This motivates the correction policy.

The earlier example with one user demanding $1$ and ten demanding $2$ would stay unpartitioned because its global first subcycle costs only $22$. It was unsuitable as a counterexample to the initialization rule.

### Continuous comparison for the correction policy

In a wholly continuous comparison, the subcycle vector is

```math
\widetilde F_{cr}=S_{cr}
=ds_c^{\ast}\sum_{i\in c}\frac{d_{ir}}{ds_i},
\qquad
\widetilde D_c=\max_r\frac{\widetilde F_{cr}}{R_r}.
```

Using $w_c=\widetilde D_c/ds_c^{\ast}$ makes the individual dominant-share targets agree across partitions, and resource saturation reproduces global continuous DRF. User count weights arise for a single resource, or when all users in a partition share some dominant resource. With complementary multi-resource demands, the correction also depends on demand composition.

The following discrete derivation uses the original correction $w_c=D_c/ds_c^{\ast}$ with the integer upper-level vector $F_c(1)$ and the scaled local calculation above. The previously explored correction $D_c/\beta_c$ and the local two-candidate subcycle procedure are superseded by this specification.

### Self-contained derivation of the tighter discrete discrepancy bounds

Fix a nonempty finite user set, a fixed partitioning, and finite positive resource capacities $R_r$. User $i$ has a nonzero, nonnegative integer demand vector $d_i$ and dominant share $ds_i=\max_r d_{ir}/R_r>0$. All shares are normalized by total system capacity. For partition $c$, write $ds_c^{\ast}=\max_{i\in c}ds_i$.

The benchmark $g_i$ is the task count produced by global greedy DRF starting from zero, selecting a user of minimum current allocated dominant share, and terminating immediately when that selected user's next task is infeasible. The nested task count is $p_i$. Ties may use any fixed rule. The discrepancy is $p_i-g_i$.

**Scaled demands and integer upper-level demands.** Define

```math
S_{cr}=\sum_{i\in c}\frac{ds_c^{\ast}}{ds_i}d_{ir},
\qquad
F_{cr}(1)=\sum_{i\in c}
\left\lfloor\frac{ds_c^{\ast}}{ds_i}\right\rfloor d_{ir}.
```

The upper-level demand is $F_c(1)$. Define its dominant share, the largest such share, and the correction policy by

```math
D_c=\max_r\frac{F_{cr}(1)}{R_r},
\qquad
D^{\ast}=\max_cD_c,
\qquad
w_c=\frac{D_c}{ds_c^{\ast}}.
```

The corrected scaled vector is

```math
\widehat F_{cr}=w_c\frac{D^{\ast}}{D_c}F_{cr}(1)
=\frac{D^{\ast}}{ds_c^{\ast}}F_{cr}(1).
```

Calculate $K=\min_{r:\,\sum_c\widehat F_{cr}>0}R_r/\sum_c\widehat F_{cr}$, without flooring $K$, and set $H=KD^{\ast}$. Upper-level final-task rounding gives

```math
y_c=\left\lfloor\frac{H}{ds_c^{\ast}}\right\rfloor.
```

A single additive heuristic pass grants at most one further copy of each partition's demand vector when it fits. Write $z_c\in\{0,1\}$ for its decision. The resulting budget is

```math
B_{cr}=(y_c+z_c)F_{cr}(1).
```

The bounds hold for any ordering of this feasible single pass. Sorting and tie choices affect the realized $z_c$.

**Exact local target and its interval.** Local PDRF computes

```math
k_c=\min_{r:S_{cr}>0}\frac{B_{cr}}{S_{cr}},
\qquad
h_c=k_cds_c^{\ast},
\qquad
p_i=\left\lfloor\frac{h_c}{ds_i}\right\rfloor.
```

Keep $k_c$ unrounded. The resulting integer allocations satisfy $\sum_{i\in c}p_i d_{ir}\le k_cS_{cr}\le B_{cr}$.

Define

```math
\alpha_c=\min_{r:S_{cr}>0}\frac{F_{cr}(1)}{S_{cr}}.
```

For $x\ge1$, put $n=\lfloor x\rfloor\ge1$. Since $x<n+1\le2n$, $x/2<\lfloor x\rfloor\le x$. Apply this with $x=ds_c^{\ast}/ds_i$, multiply by $d_{ir}$, and sum. For each demanded resource,

```math
\frac12 S_{cr}<F_{cr}(1)\le S_{cr}.
```

At least one positive demand makes the lower inequality strict. Thus $1/2<\alpha_c\le1$. This is a universal bound; the actual $\alpha_c$ is directly computable.

Substitution of $B_c$ gives exactly

```math
k_c=(y_c+z_c)\alpha_c,
\qquad
h_c=\alpha_cds_c^{\ast}(y_c+z_c).
```

From $H/ds_c^{\ast}-1<y_c\le H/ds_c^{\ast}$, define the endpoints

```math
a_c=\alpha_c[H+(z_c-1)ds_c^{\ast}],
\qquad
b_c=\alpha_c[H+z_cds_c^{\ast}].
```

Then

```math
a_c<h_c\le b_c.
```

These endpoints retain the realized heuristic decision. Their width is $\alpha_cds_c^{\ast}$, compared with $2\alpha_cds_c^{\ast}$ when both decisions are enclosed in the previous common interval.

Since $p_i=\lfloor h_c/ds_i\rfloor$ is nonnegative,

```math
\max\left(0,\left\lfloor\frac{a_c}{ds_i}\right\rfloor\right)
\le p_i
\le
\left\lfloor\frac{b_c}{ds_i}\right\rfloor.
```

The strict lower target inequality does not generally increase its floored endpoint by one. Two distinct real values can have the same floor.

**Bounding the actual discrete DRF allocation.** For this proof define the aggregate coefficients and two reference quantities

```math
T_r=\sum_c\frac{S_{cr}}{ds_c^{\ast}}
=\sum_i\frac{d_{ir}}{ds_i},
\qquad
h_0=\min_{r:T_r>0}\frac{R_r}{T_r},
\qquad
h_-=\min_{r:T_r>0}
\frac{R_r-\sum_i d_{ir}}{T_r}.
```

These are auxiliary arithmetic quantities. The comparison remains between integer allocations $p_i$ and $g_i$. Resources with $T_r=0$ have no demand and are omitted from these minima. The value $h_-$ may be negative.

At greedy DRF termination, write $\ell=\min_i g_i ds_i$. Then

```math
\ell\le g_i ds_i\le\ell+ds_i.
```

For a user receiving a task, its share immediately before its last assignment was a minimum and cannot exceed the final minimum $\ell$. Its last task raises the share by $ds_i$. Users receiving zero tasks also satisfy the inequality.

Feasibility implies, for each resource,

```math
\ell T_r
\le\sum_i(g_i ds_i)\frac{d_{ir}}{ds_i}
=\sum_i g_i d_{ir}
\le R_r.
```

Hence $\ell\le h_0$.

Let $j$ be the user selected when DRF terminates, and let $r$ be a blocking resource. Its current share is exactly $g_jds_j=\ell$. Splitting out that user's term gives

```math
\begin{aligned}
R_r
&<\sum_i g_i d_{ir}+d_{jr}\\
&=\ell\frac{d_{jr}}{ds_j}+d_{jr}
+\sum_{i\ne j}(g_i ds_i)\frac{d_{ir}}{ds_i}\\
&\le\ell T_r+\sum_i d_{ir}.
\end{aligned}
```

Therefore

```math
\ell>
\frac{R_r-\sum_i d_{ir}}{T_r}
\ge h_-.
```

Combining the estimates gives $h_-<g_i ds_i\le h_0+ds_i$. Since $g_i$ is a nonnegative integer,

```math
\max\left(0,\left\lfloor\frac{h_-}{ds_i}\right\rfloor+1\right)
\le g_i
\le
\left\lfloor\frac{h_0}{ds_i}\right\rfloor+1.
```

The strict inequality $g_i>h_-/ds_i$ justifies the added one in the lower endpoint.

This DRF estimate improves the previous $h_0-ds^{\ast}$ reference. Indeed, $\sum_i d_{ir}\le ds^{\ast}T_r$ implies

```math
h_-\ge h_0-ds^{\ast}.
```

**Subtracting the integer bounds.** To bound $p_i-g_i$ from below, subtract the upper DRF endpoint from the lower nested endpoint. For the upper bound, subtract the lower DRF endpoint from the upper nested endpoint. This gives

```math
\boxed{
\begin{aligned}
p_i-g_i
&\ge
\max\left(0,\left\lfloor\frac{a_c}{ds_i}\right\rfloor\right)
-\left\lfloor\frac{h_0}{ds_i}\right\rfloor-1,\\[2mm]
p_i-g_i
&\le
\left\lfloor\frac{b_c}{ds_i}\right\rfloor
-\max\left(0,\left\lfloor\frac{h_-}{ds_i}\right\rfloor+1\right).
\end{aligned}
}
```

Both bounds are inclusive integers. They account for upper-level task rounding, the original correction policy, scaled-demand local PDRF with unrounded $k_c$, final user-task rounding, and the realized single-pass extension decision.

For reference, discarding the realized $z_c$, replacing $h_-$ with $h_0-ds^{\ast}$, and relaxing the floors recovers the earlier valid real-valued enclosure

```math
\frac{\alpha_c(H-ds_c^{\ast})-h_0}{ds_i}-2
<p_i-g_i
<
\frac{\alpha_c(H+ds_c^{\ast})-h_0+ds^{\ast}}{ds_i}.
```

The new integer interval is contained in the integer interval implied by that enclosure. It supplies a sharper guarantee without changing the allocation algorithm. Worst-case attainability and practical acceptable ranges remain to be established. Residual resource capacity continues to serve as the arrival buffer.

### Verification and remaining work

Exact-rational checks on 500 generated multi-resource cases verified the strict target interval and inclusive discrepancy endpoints against direct global greedy DRF, totaling 3,504 user-level comparisons. The checks cover algebraic states independently of the global service guarantee. The proof above supplies the general result.

Remaining work includes worst-case attainability, useful parameter ranges, the weighted sorting convention and tie policy, and the temporal effects of retaining partition budgets between rebalances. Empirical claims about initialization or workload behavior require their own experiment specification.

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
An arrival triggering recomputation ends this waiting period and has zero continuation time. The state must retain demand composition because departing users release different resource vectors. Users with identical demands can be grouped as described below.

Let $Q_r(S)$ be expected accumulated utilization of resource $r$ until that recomputation. Since instantaneous utilization is $u_r(S)=1-L_r/B_r$,
```math
Q_r(S)=
\frac{
1-L_r/B_r+\lambda\sum_{d\in A(h,L)}\pi(d)Q_r(S^{+d})
+\delta\sum_{i=1}^{n}Q_r(S^{-i})
}{\lambda+n\delta}.
```
These are first-event equations for nonnegative expected quantities. Under the fixed-target, finite-support, positive-service premises below, their expected values are finite and uniquely determined by a finite linear system. Numerical evaluation remains to be carried out.

For a rolling window of duration $W$, with $s$ a dummy time variable,
```math
\bar u_r(t;W)=1-\frac1{WB_r}\int_{t-W}^{t}L_r(s)\,ds,
```
and its expectation is obtained by replacing $L_r(s)$ with $\mathbb E[L_r(s)]$. Computing these expectations requires the state evolution, including allocation resets.

Under an appropriate stationary or regenerative description with finite mean intervals, the ratio of expected accumulated utilization to expected interval duration gives time-weighted utilization. Successive recomputations can have different starting states, so their starting-state distribution must be accounted for.

## Explicit meanings of the interval quantities

Let $\theta$ be the random time from the present state $S$ until the arrival triggering the next full PDRF recomputation. Allocation resets are treated as instantaneous in this stochastic model; their runtime is a separate computational cost. Then

```math
T(S)=\mathbb E[\theta\mid S],
\qquad
Q_r(S)=\mathbb E\!\left[
\int_0^\theta\left(1-\frac{L_r(s)}{B_r}\right)\,ds
\,\middle|\,S\right].
```

Here $s$ measures elapsed time from the present. Both quantities have units of time: utilization of one half maintained for two hours contributes one hour to the utilization integral. The interval excludes the allocation after the triggering arrival.

## Finite state description at a fixed target

Fix $h$ until the next recomputation and retain it even if departures temporarily empty the pool. Assume $g(d;h)\ge1$ for every demand type of positive arrival probability. The demand types present initially and possible during this interval form a finite set; initial types outside $\mathcal D$, if any, can be included with zero arrival probability.

Let $n_d$ be the active user count of type $d$. The residual capacity is

```math
L_r=B_r-\sum_d n_d g(d;h)d_r.
```

Because session durations are independent exponentials with common departure rate $\delta$, departures of type $d$ have rate $n_d\delta$. Fitting arrivals of type $d$ have rate $\lambda\pi(d)$. Identical users need no individual identities for this analysis. Grouping is an analytical simplification and adds no requirement to the allocation implementation.

Each active user holds a positive integer amount of at least one resource. Consequently

```math
\sum_d n_d\le N,
\qquad N=\left\lfloor\sum_r B_r\right\rfloor.
```

This is a crude bound in the chosen integer resource units. Finite demand support and bounded counts give finitely many feasible states at this fixed $h$. The first-event equations therefore form a finite linear system, even though enumerating it may be expensive.

### Finite expected time to the recomputation trigger

From any feasible state, $N+1$ consecutive arrivals without an intervening departure must trigger recomputation by the last arrival. Before the trigger, the probability that the next event is an arrival is at least

```math
a=\frac{\lambda}{\lambda+N\delta}>0.
```

Thus each block of at most $N+1$ events has conditional probability at least $\varepsilon=a^{N+1}$ of reaching the trigger. The number of event blocks needed is bounded in expectation by $1/\varepsilon$. Every event holding time has conditional mean at most $1/\lambda$, so

```math
\frac1\lambda\le T(S)\le
\frac{N+1}{\lambda\varepsilon}<\infty,
\qquad
0\le Q_r(S)\le T(S).
```

The upper bound proves finiteness; it is not proposed as a useful performance estimate. Absorption at the trigger occurs almost surely, giving unique finite solutions of the interval equations. This result does not establish feasibility of the allocation performed after the trigger.

### Expected number of arrivals served from the buffer

Let $A_{\mathrm{buf}}(S)$ be the expected number of arrivals served from residual capacity before the next recomputation. The Poisson arrival count up to the stopping time $\theta$, including the triggering arrival, has expectation $\lambda T(S)$. This follows by stopping its compensated counting process, using the finite expectation established above. Exactly one arrival terminates the interval. Therefore

```math
A_{\mathrm{buf}}(S)=\lambda T(S)-1.
```

Departures can replenish the buffer during this interval and are already included in the state evolution.

## Task operations at the next full recomputation

For a nonfitting newcomer of type $d$, let $g_i$ and $g_i'$ be incumbent user $i# 4. Checkpoint on bound tightness and the next investigation

## Tightness investigation

The tighter integer discrepancy bounds in Section 2 remain valid. Synthetic exact-rational checks indicate that they can be loose. Empirical ranges are experiment-specific.

A finite exhaustive sweep considered one resource, user counts from two to five, nondecreasing task demands from 1 through 6, and integer capacities from the sum of demands through 40. This produced 11,746 settings. In 8,645 settings the scaled first subcycle fit without partitioning, so ordinary PDRF could operate directly on the full capacity. Of the remaining settings, 2,261 passed the nested initialization and 840 failed the upper-level allocation and service check even after distinct dominant shares were separated. The accepted partitioned settings contained 10,399 user allocations, with discrepancies from minus two through plus two and mean integer-bound width approximately 2.06 tasks. A separate exploratory sample of 1,500 two- or three-resource settings also checked both raw and weight-adjusted sorting conventions. These experiments provide finite evidence.

For all comparisons, greedy DRF selects minimum allocated dominant share, breaks ties by user index, and terminates when its selected user's next task is infeasible.

## Families with growing task discrepancy

For integer $t\ge2$, take one resource with capacity $14t$ and demands $(1,1,2t,4t+1)$. The initial first-subcycle cost is $16t+3>14t$. The first bisection groups the first three users and leaves the fourth alone. Their first-subcycle totals are $6t$ and $4t+1$. Upper-level allocation and the single-pass extension give those same budgets, satisfying the local service checks. Nested allocations are $(2t,2t,1,1)$ and global greedy DRF allocations are $(3t,3t-1,2,1)$. Thus discrepancies are $(-t,1-t,-1,0)$. All final partition factors $\alpha_c$ equal one. Residual capacity is $4t-1$, approaching a fraction $2/7$ of the total. The first user's tighter bound is $[-2t-1,\lfloor3t/2\rfloor]$.

For integer $t\ge1$, take capacity $30t$ and demands $(1,6t+1,12t)$. The initial partition fails. The first bisection fails the subsequent scaled-demand service check, and the next separates all three users. Nested allocations are $(10t+1,1,1)$ and global greedy DRF allocations are $(6t+2,1,1)$. The first user's discrepancy is $4t-1$, enclosed by $[-1,6t+1]$. Again $\alpha_c=1$ in the final partitions. Residual capacity is $2t-2$, approaching a fraction $1/15$.

These families demonstrate growing negative and positive task discrepancies for the current nested scheme. They are compatible with bounds depending on dominant-share ratios. Both families were checked under the two candidate sorting conventions.

## Initialization limitation

With one resource of capacity 4 and demands $(1,3)$, one task per user fits. After splitting into singleton partitions, the weighted upper-level PDRF base allocation gives budgets 2 and 0. The residual of 2 cannot fund another copy of the second partition's demand 3. The single-pass extension therefore cannot supply its service minimum. Further refinement cannot separate singleton partitions. Failure of this procedure consequently does not establish a shortage of total resources.

## Proposed compositional lower bound

The user proposed composing the ordinary PDRF lower bound of minus one task across the two levels. An upper-level task represents a partition subcycle, suggesting a candidate bound
$ p_i-g_i\ge-\lfloor ds_c^{\ast}/ds_i\rfloor-1 $.

This is a conjecture pending a proof that the upper- and lower-level DRF benchmarks compose appropriately. Converting a subcycle difference into task counts also requires checking the exact rounding convention. No violations were found among 10,399 accepted exhaustive user allocations or 1,272 accepted random user allocations under each of the two sorting conventions. These finite checks do not prove the conjecture.

## DRF nesting investigation checkpoint

This records the investigation opened before the change of priorities in the roadmap below. It is a complementary line of work and no longer the immediate next step.

Temporarily set PDRF aside and analyze DRF at both allocation levels. First establish the continuous effect of aggregation and the correction weights, then study discrete upper-level and local greedy DRF. Compare the resulting nested allocation directly with global greedy DRF. The aim is to identify discrepancies caused by nesting itself before reintroducing the PDRF approximation at each level.


# 5. Global roadmap

## Priority 1: Consolidate the standalone dynamic unit

Use Sections 1 and 3 as the starting point. Keep the unit independent of partition design: one pool, fixed resource capacities, fixed per-user Leontief demands during each session, event-driven arrivals and departures, and a common target retained between full allocations.

State the minimum-capacity and positive-service premises precisely, including the states and arriving demands to which the stochastic analysis applies. A fixed finite pool with unrestricted Poisson arrivals and independent session durations does not automatically satisfy these premises for every possible population. Distinguish results conditional on feasible operation from any admission or capacity policy needed outside it; that policy remains to be determined.

Consolidate the allocation, departure, recomputation, and empty-system conventions before extending the analysis. Retain final-task rounding: do not floor the subcycle multiplier before scaling user ratios.

## Priority 2: Analyze dynamic operation against static PDRF

Continue the single-partition arrival-departure analysis before constructing the global structure.

1. Evaluate the fit probability and characterize how demand spread, arrival rate, session duration, and capacity affect use of the residual buffer.
2. Develop the first-event equations into usable results for the time between recomputations and time-weighted resource utilization. Establish the conditions under which the required expectations are finite.
3. Derive the expected task starts and stops needed at a subsequent full recomputation. Count changes from existing allocations, retaining unaffected tasks.
4. Compare with fresh PDRF at every event on the same demand and session trace. Assess allocation behavior, rolling utilization, recomputation frequency and runtime, and task operations. Keep initialization distinct from subsequent full recomputations.

The intended result is a clear account of when retaining an allocation and using its residual capacity improves dynamic operation, and what utilization or allocation trade-off accompanies that improvement. No cross-round fairness guarantee is assumed.

## Priority 3: Validate the unit and identify useful operating ranges

Use controlled synthetic demand generation with adjustable dominant-share spread, alongside trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating other effects; vary session-duration distributions separately when studying variability.

Check the analytical quantities against event-driven simulations. Report duration-weighted utilization and the mean task operations per subsequent full recomputation, together with computation costs. Determine useful operating ranges rather than assuming that the static allocation discrepancy directly measures unused capacity or dynamic performance.

## Priority 4: Assess the optional partitioned extension

After the unit is understood, return to the preliminary scheme in Section 2.

- Complete the initialization and failure policies, including the stopping rule for refinement. Failure of the current budget allocator does not by itself prove that total capacity is insufficient.
- Settle the upper-level correction policy, weighted extension ordering, and tie rule. Identify the exact fairness guarantees available at each level and the resulting hierarchical claim.
- Analyze the cost of allocating all partition budgets from scratch and applying the resulting allocation changes. Use that computational budget to determine how frequent global rebalancing can feasibly be.
- Evaluate independent local recomputation, retained partition budgets, and the use of residual capacity during arrivals and departures. Boundary and partition-count changes remain explicit reconfiguration operations.

This extension should justify its additional complexity through the service-capacity regime it supports and its measured dynamic behavior.

## Complementary track: Nested versus unpartitioned allocation

Preserve the proven discrete bounds in Section 2 and the exploratory results and limitations in Section 4. Separate effects of nesting, weighting, and discrete PDRF approximation when interpreting discrepancies.

Continue this track when a sharper comparison is useful and the analytical cost is justified. A proof of individual equivalence to unpartitioned DRF is not a project requirement. The simpler compositional task bound recorded in Section 4 is not an established guarantee and must not be used as one.

The partitioned model can instead be assessed through precisely stated fairness at both levels, supplemented by the available discrepancy bounds. This does not change the priority of completing the standalone dynamic analysis.

## Current checkpoint

The allocation rules, preliminary partition mechanism, and discrete comparison bounds are documented. The single-partition analysis now includes a finite count-state formulation, finite expected time to the next recomputation trigger under its stated premises, the buffered-arrival identity, terminal task-operation equations, and conditional long-run performance formulas. Numerical temporal performance, sustained feasibility and the recomputation-state distribution, the complete hierarchical fairness claim, and the practical rebalance budget remain open. The immediate focus remains the standalone dynamic unit.
s allocations before and after PDRF recomputation. Let $g_{\mathrm{new}}'$ be the newcomer's new allocation and write $[x]_+=\max(x,0)$. Provided the recomputation supplies the assumed feasible positive-service allocation, define

```math
C_+(S,d)=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}[g_i'-g_i]_+,
\qquad
C_-(S,d)=\sum_{i\text{ incumbent}}[g_i-g_i']_+.
```

Thus the total number of task operations at that recomputation is

```math
C_+(S,d)+C_-(S,d)
=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}|g_i'-g_i|.
```

Retained incumbent tasks contribute zero operations. Release decreases before applying increases, as in Section 1.

Let $V_+(S)$ and $V_-(S)$ be the expected starts and stops at the next full recomputation. Conditioning on the next event gives

```math
V_\pm(S)=
\frac{
\lambda\sum_{d\in A(h,L)}\pi(d)V_\pm(S^{+d})
+\delta\sum_{i=1}^{n}V_\pm(S^{-i})
+\lambda\sum_{d\notin A(h,L)}\pi(d)C_\pm(S,d)
}{\lambda+n\delta}.
```

The first two terms continue toward recomputation; the last incurs the terminal cost. Starts for fitting arrivals and stops due directly to departures are excluded from $V_\pm$, as are initialization operations. These events still change the state.

If some terminal recomputation is infeasible, its $C_\pm$ values require a specified failure policy. The unconditional interval operation equations cannot be evaluated by silently discarding such outcomes. The waiting-time and pre-trigger utilization equations do not require that terminal allocation to succeed.

## Connecting successive recomputations: conditional long-run results

Let $S_j$ be the state immediately after full recomputation $j$, including its new target. Assume sustained feasible operation and a stationary, ergodic regime for this sequence, with finite mean interval duration. Let $\nu(S)$ be the distribution of starting states sampled at recomputations, rather than at arbitrary times. Its existence and determination remain open for the current operational specification.

Define

```math
\overline T=\sum_S\nu(S)T(S).
```

Then the long-run full-recomputation rate is

```math
f=\frac1{\overline T}.
```

The time-averaged utilization of resource $r$ is

```math
U_r=\frac{\sum_S\nu(S)Q_r(S)}{\overline T}.
```

This is a ratio of expected accumulated utilization to expected duration. It is not the average of $Q_r(S)/T(S)$ over starting states, nor the expected random interval-average utilization. It also does not by itself specify transient rolling-window behavior.

The mean task operations per subsequent full recomputation and their rate per unit time are

```math
\overline V=\sum_S\nu(S)[V_+(S)+V_-(S)],
\qquad
\text{operation rate at full recomputations}
=\frac{\overline V}{\overline T}.
```

These exclude task operations at ordinary fitting arrivals and departures. Initialization is excluded.

When all arrivals are either served from the buffer or trigger a full recomputation, the long-run fraction served from residual capacity is

```math
1-\frac f\lambda
=1-\frac1{\lambda\overline T}.
```

The resulting bound $f\le\lambda$ is consistent with recomputation occurring only at arrivals.

Unrestricted Poisson arrivals and finite capacities do not automatically guarantee sustained positive service. The minimum-capacity premise supports local feasible operation but does not establish an indefinitely feasible stochastic process. A policy or scope resolving eventual infeasible populations is still required before these conditional long-run formulas can be asserted for the complete system.

## Remaining analysis

Numerically evaluate fit probabilities and the finite interval equations, and identify useful parameter dependence beyond the crude finiteness bound. Determine terminal task-change costs under feasible recomputation and resolve failure handling where needed. Specify sustained feasible operation before establishing the recomputation-state distribution $\nu$ and evaluating long-run quantities. Compare dynamic performance with fresh PDRF on the same event trace. The computational budget of global rebalancing follows after the single-partition behavior is understood.

# 4. Checkpoint on bound tightness and the next investigation

## Tightness investigation

The tighter integer discrepancy bounds in Section 2 remain valid. Synthetic exact-rational checks indicate that they can be loose. Empirical ranges are experiment-specific.

A finite exhaustive sweep considered one resource, user counts from two to five, nondecreasing task demands from 1 through 6, and integer capacities from the sum of demands through 40. This produced 11,746 settings. In 8,645 settings the scaled first subcycle fit without partitioning, so ordinary PDRF could operate directly on the full capacity. Of the remaining settings, 2,261 passed the nested initialization and 840 failed the upper-level allocation and service check even after distinct dominant shares were separated. The accepted partitioned settings contained 10,399 user allocations, with discrepancies from minus two through plus two and mean integer-bound width approximately 2.06 tasks. A separate exploratory sample of 1,500 two- or three-resource settings also checked both raw and weight-adjusted sorting conventions. These experiments provide finite evidence.

For all comparisons, greedy DRF selects minimum allocated dominant share, breaks ties by user index, and terminates when its selected user's next task is infeasible.

## Families with growing task discrepancy

For integer $t\ge2$, take one resource with capacity $14t$ and demands $(1,1,2t,4t+1)$. The initial first-subcycle cost is $16t+3>14t$. The first bisection groups the first three users and leaves the fourth alone. Their first-subcycle totals are $6t$ and $4t+1$. Upper-level allocation and the single-pass extension give those same budgets, satisfying the local service checks. Nested allocations are $(2t,2t,1,1)$ and global greedy DRF allocations are $(3t,3t-1,2,1)$. Thus discrepancies are $(-t,1-t,-1,0)$. All final partition factors $\alpha_c$ equal one. Residual capacity is $4t-1$, approaching a fraction $2/7$ of the total. The first user's tighter bound is $[-2t-1,\lfloor3t/2\rfloor]$.

For integer $t\ge1$, take capacity $30t$ and demands $(1,6t+1,12t)$. The initial partition fails. The first bisection fails the subsequent scaled-demand service check, and the next separates all three users. Nested allocations are $(10t+1,1,1)$ and global greedy DRF allocations are $(6t+2,1,1)$. The first user's discrepancy is $4t-1$, enclosed by $[-1,6t+1]$. Again $\alpha_c=1$ in the final partitions. Residual capacity is $2t-2$, approaching a fraction $1/15$.

These families demonstrate growing negative and positive task discrepancies for the current nested scheme. They are compatible with bounds depending on dominant-share ratios. Both families were checked under the two candidate sorting conventions.

## Initialization limitation

With one resource of capacity 4 and demands $(1,3)$, one task per user fits. After splitting into singleton partitions, the weighted upper-level PDRF base allocation gives budgets 2 and 0. The residual of 2 cannot fund another copy of the second partition's demand 3. The single-pass extension therefore cannot supply its service minimum. Further refinement cannot separate singleton partitions. Failure of this procedure consequently does not establish a shortage of total resources.

## Proposed compositional lower bound

The user proposed composing the ordinary PDRF lower bound of minus one task across the two levels. An upper-level task represents a partition subcycle, suggesting a candidate bound
$ p_i-g_i\ge-\lfloor ds_c^{\ast}/ds_i\rfloor-1 $.

This is a conjecture pending a proof that the upper- and lower-level DRF benchmarks compose appropriately. Converting a subcycle difference into task counts also requires checking the exact rounding convention. No violations were found among 10,399 accepted exhaustive user allocations or 1,272 accepted random user allocations under each of the two sorting conventions. These finite checks do not prove the conjecture.

## DRF nesting investigation checkpoint

This records the investigation opened before the change of priorities in the roadmap below. It is a complementary line of work and no longer the immediate next step.

Temporarily set PDRF aside and analyze DRF at both allocation levels. First establish the continuous effect of aggregation and the correction weights, then study discrete upper-level and local greedy DRF. Compare the resulting nested allocation directly with global greedy DRF. The aim is to identify discrepancies caused by nesting itself before reintroducing the PDRF approximation at each level.


# 5. Global roadmap

## Priority 1: Consolidate the standalone dynamic unit

Use Sections 1 and 3 as the starting point. Keep the unit independent of partition design: one pool, fixed resource capacities, fixed per-user Leontief demands during each session, event-driven arrivals and departures, and a common target retained between full allocations.

State the minimum-capacity and positive-service premises precisely, including the states and arriving demands to which the stochastic analysis applies. A fixed finite pool with unrestricted Poisson arrivals and independent session durations does not automatically satisfy these premises for every possible population. Distinguish results conditional on feasible operation from any admission or capacity policy needed outside it; that policy remains to be determined.

Consolidate the allocation, departure, recomputation, and empty-system conventions before extending the analysis. Retain final-task rounding: do not floor the subcycle multiplier before scaling user ratios.

## Priority 2: Analyze dynamic operation against static PDRF

Continue the single-partition arrival-departure analysis before constructing the global structure.

1. Evaluate the fit probability and characterize how demand spread, arrival rate, session duration, and capacity affect use of the residual buffer.
2. Develop the first-event equations into usable results for the time between recomputations and time-weighted resource utilization. Establish the conditions under which the required expectations are finite.
3. Derive the expected task starts and stops needed at a subsequent full recomputation. Count changes from existing allocations, retaining unaffected tasks.
4. Compare with fresh PDRF at every event on the same demand and session trace. Assess allocation behavior, rolling utilization, recomputation frequency and runtime, and task operations. Keep initialization distinct from subsequent full recomputations.

The intended result is a clear account of when retaining an allocation and using its residual capacity improves dynamic operation, and what utilization or allocation trade-off accompanies that improvement. No cross-round fairness guarantee is assumed.

## Priority 3: Validate the unit and identify useful operating ranges

Use controlled synthetic demand generation with adjustable dominant-share spread, alongside trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating other effects; vary session-duration distributions separately when studying variability.

Check the analytical quantities against event-driven simulations. Report duration-weighted utilization and the mean task operations per subsequent full recomputation, together with computation costs. Determine useful operating ranges rather than assuming that the static allocation discrepancy directly measures unused capacity or dynamic performance.

## Priority 4: Assess the optional partitioned extension

After the unit is understood, return to the preliminary scheme in Section 2.

- Complete the initialization and failure policies, including the stopping rule for refinement. Failure of the current budget allocator does not by itself prove that total capacity is insufficient.
- Settle the upper-level correction policy, weighted extension ordering, and tie rule. Identify the exact fairness guarantees available at each level and the resulting hierarchical claim.
- Analyze the cost of allocating all partition budgets from scratch and applying the resulting allocation changes. Use that computational budget to determine how frequent global rebalancing can feasibly be.
- Evaluate independent local recomputation, retained partition budgets, and the use of residual capacity during arrivals and departures. Boundary and partition-count changes remain explicit reconfiguration operations.

This extension should justify its additional complexity through the service-capacity regime it supports and its measured dynamic behavior.

## Complementary track: Nested versus unpartitioned allocation

Preserve the proven discrete bounds in Section 2 and the exploratory results and limitations in Section 4. Separate effects of nesting, weighting, and discrete PDRF approximation when interpreting discrepancies.

Continue this track when a sharper comparison is useful and the analytical cost is justified. A proof of individual equivalence to unpartitioned DRF is not a project requirement. The simpler compositional task bound recorded in Section 4 is not an established guarantee and must not be used as one.

The partitioned model can instead be assessed through precisely stated fairness at both levels, supplemented by the available discrepancy bounds. This does not change the priority of completing the standalone dynamic analysis.

## Current checkpoint

The allocation rules, stochastic first-event equations, preliminary partition mechanism, and discrete comparison bounds are documented. The immediate next task is to consolidate and analyze the single-partition dynamic model. Finite-expectation results, evaluated temporal performance, the complete hierarchical fairness claim, and the practical rebalance budget remain to be established.
