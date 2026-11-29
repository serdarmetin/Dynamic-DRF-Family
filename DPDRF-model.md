# DPDRF: problem definition, preliminaries, and mechanisms

Current specification, 28 November 2026. This document follows the manuscript narrative. The [roadmap](ROADMAP.md) gives the active work plan; the [analysis](docs/plain-policy-analysis.md) gives the plain-policy derivations. Experimental corrections and redesign are identified separately from the mathematical model.

## 1. Problem and contribution

Shared computing systems must distribute several resource types among users with heterogeneous task requirements. Aggregate resource utilisation describes how much capacity is occupied; it does not describe how service is distributed among users.

In a changing user pool, retaining allocations avoids interruption but can preserve shares acquired under earlier, lower competition. Reallocating can readjust service, at the cost of scheduling work and task allocation changes. DPDRF uses PDRF precomputation and residual capacity to manage this trade-off.

The narrative is:

1. Define users, tasks, sessions, and dominant shares.
2. Explain how the dynamic DRF policies retain or readjust allocations.
3. Introduce plain DPDRF: residual capacity admits newcomers between full computations.
4. Establish the plain mechanism's service condition, share bounds, and arrival–departure analysis.
5. Introduce the PDRF extension and a configurable reserve.
6. Evaluate utilisation, lower-end service, response, computation, and task changes under independently controlled workloads.

The algorithmic mechanism, analytical properties, and empirical results have distinct roles. Historical measurements motivate the design; corrected experiments will support the revised numerical conclusions.

## 2. System model and preliminaries

### 2.1 Resources, users, and tasks

There are m resource types with fixed capacities R_r > 0. User i declares a fixed, nonzero demand vector with nonnegative integer components:

```math
d_i=(d_{i1},\ldots,d_{im}),\qquad d_{ir}\in\mathbb Z_{\ge0}.
```

One task requires the full vector in fixed proportions: these are Leontief resource requirements. Allocating g_i tasks requires g_i d_ir units of resource r.

Users do not declare explicit maximum task counts. The mechanism determines how many tasks they may be allocated within the fairness scheme and finite capacities.

Each allocated task continuously utilises resources according to its declared vector. Reported utilisation is modelled consumption under that assumption, not hardware-consumption measurements from execution traces.

### 2.2 Dominant shares and the fairness criterion

The per-task dominant share and currently allocated dominant share are

```math
ds_i=\max_{1\le r\le m}\frac{d_{ir}}{R_r},
\qquad q_i(t)=g_i(t)ds_i.
```

A resource attaining the maximum is a dominant resource of user i. All shares use total fixed capacity; residual capacity and reserve parameters do not change their denominator.

Max-min fairness recursively maximises the smallest shares: maximise the minimum, preserve that value while maximising the next-smallest share, and continue. Equivalently, the sorted shares are lexicographically maximised. DRF applies the criterion to dominant shares.

For the task-by-task DRF procedure that stops at an infeasible minimum-share assignment, the allocated shares satisfy

```math
q_i-ds_i\le\min_j q_j
```

for every allocated user. This task-level property is distinct from the skip rule used for continued dynamic filling in the comparison policies below.

### 2.3 Sessions and events

User i arrives at a_i and departs at b_i > a_i. Define

```math
\ell_i=b_i-a_i,\qquad
\mathcal I(t)=\{i:a_i\le t<b_i\},\qquad
n(t)=|\mathcal I(t)|.
```

A session is the user's residence in the system. Its duration is externally determined; allocating more tasks increases delivered service without shortening the session.

Tasks hold their resources until the scheduler removes their allocation or the user departs. At departure all that user's allocations are released. There are no separate within-session task-completion events. Users may receive several concurrent tasks, and their task counts may change.

### 2.4 Allocated resources, utilisation, and residual capacity

```math
C_r(t)=\sum_{i\in\mathcal I(t)}g_i(t)d_{ir},
\qquad
u_r(t)=\frac{C_r(t)}{R_r},
\qquad
L_r(t)=R_r-C_r(t).
```

Feasibility requires C_r(t) <= R_r for every r. L_r is an absolute quantity, whereas u_r and ds_i are fractions.

For an observed interval,

```math
U_r(t_0,t_1)=
\frac1{t_1-t_0}\int_{t_0}^{t_1}u_r(t)\,dt.
```

The residual capacity used to admit newcomers is a capacity buffer, not a waiting-task queue. Utilisation remains measured against total capacity.

### 2.5 Service, response, and operational measurements

For a completed session,

```math
J_i=\int_{a_i}^{b_i}q_i(t)\,dt,
\qquad
\bar q_i=\frac{J_i}{\ell_i}.
```

J_i measures accumulated dominant-share service; average share measures allocation intensity. Waiting with zero tasks contributes zero. Completed-user service distributions give each user equal weight and retain zero service. Initial and later-arrival cohorts, unserved departures, and incomplete sessions are distinguished.

First-service waiting is elapsed absolute time from arrival to the first positive allocation. It is not duration-weighted. Users departing unserved are reported separately from observed waits among served users.

Scheduler computation and execution of allocation changes are separate costs. Report full attempts, successful computations, assignment/fit steps, busy time, starts, and stops with explicit counting conventions. Do not equate task-unit changes with individual OS context switches or infer hardware switching delays from CPU computation.

## 3. Plain DPDRF

### 3.1 Full PDRF calculation

For a nonempty active set I, define

```math
ds^{\ast}=\max_{i\in I}ds_i,\qquad
S_r=\sum_{i\in I}\frac{ds^{\ast}}{ds_i}d_{ir},\qquad
k=\min_{r:S_r>0}\frac{R_r}{S_r}.
```

A user attaining ds* is a pivot. In the [PDRF terminology](https://arxiv.org/abs/2507.08846), the collection of scaled demand bundles, one per user, is a subcycle. These subcycles may contain fractional task equivalents. The subcycle is scaled by k to the available capacities, and integer task counts are obtained afterward:

```math
h=kds^{\ast},\qquad
p_i=\left\lfloor k\frac{ds^{\ast}}{ds_i}\right\rfloor
=\left\lfloor\frac h{ds_i}\right\rfloor.
```

Round only the final task count; do not floor k first. The implementation retains h without rounding for subsequent admissions.

Feasibility follows from

```math
\sum_i p_i d_{ir}\le kS_r\le R_r.
```

### 3.2 Minimum service and the stopping condition

Capacity for at least one complete subcycle iteration means k >= 1. This is equivalent to every user receiving at least one task from the full PDRF calculation: every ratio ds*/ds_i is at least one, and a pivot receives floor(k) tasks.

Initialisation must satisfy this condition. The first later triggered computation with k < 1 is service-guarantee failure; observation stops before applying the failed allocation candidate.

This is an algorithmic service condition. It does not establish that every feasible allocation serving all users has become impossible. Existing positive allocations can remain feasible even when a fresh PDRF calculation fails its subcycle condition.

### 3.3 Stored state and direct admission

After a successful full allocation, retain:

- the allocation level h;
- each user's task count;
- residual quantities L_r;
- reference totals C_r^ref equal to the actual allocated quantities after that full allocation.

For newcomer i, propose floor(h/ds_i). Admit directly if that count is positive and its whole resource bundle fits the residual capacities. Incumbent counts, h, and reference totals remain unchanged.

A zero or non-fitting base proposal triggers full PDRF on the enlarged pool. A successful computation replaces h and the references.

An initially empty system initialises upon its first arrival. If a previously initialised pool empties, retain the last h and references; skip the departure trigger until users remain.

### 3.4 Departures and the relative-drop trigger

A departure releases its user's entire allocation. If survivors remain, full recomputation is triggered when

```math
C_r<(1-\varepsilon)C_r^{\mathrm{ref}}
\quad\text{for every }r\text{ with }C_r^{\mathrm{ref}}>0.
```

The retained setting is epsilon = 0.10: a strict relative drop exceeding 10% on every positive-reference resource, not a ten-percentage-point utilisation drop. DPDRF uses this trigger because ordinary departures otherwise leave survivor counts unchanged.

Direct arrivals and ordinary departures do not reset references. Every successful full allocation does. A triggered failure stops observation without applying the failed allocation candidate.

### 3.5 Net allocation changes

For a successful recomputation, apply

```math
\Delta g_i=p_i-g_i,\qquad
N_{\mathrm{start}}=\sum_i[\Delta g_i]_+,\qquad
N_{\mathrm{stop}}=\sum_i[-\Delta g_i]_+.
```

Here [x]_+ = max(x,0), the newcomer's old count is zero, and departure recomputations include survivors only. Ordinary departure releases are counted separately.

Apply decreases before increases. This keeps intermediate resource totals bounded by the feasible final allocation. Tasks retained in both old and new allocations need not be interrupted.

### 3.6 Share bounds and cost

PDRF's fixed-pool discrepancy bounds compare its count p_i with the corresponding original DRF count:

```math
-1\le p_i-g_i^{\mathrm{DRF}}<\frac{ds^{\ast}}{ds_i}.
```

The rounding formula also gives

```math
h-ds_i<p_i ds_i\le h.
```

Plain DPDRF preserves the latter bound between full allocations: direct arrivals use the retained formula and departures leave surviving counts unchanged. Thus every active user is less than its own per-task dominant share below the largest current allocated dominant share. The level can change on recomputation; there is no historical-service offset.

Full PDRF requires O(nm) arithmetic work; a direct admission or ordinary departure requires O(m). For fixed m these are linear and constant time in n, respectively.

## 4. Arrival–departure analysis

The [detailed analysis](docs/plain-policy-analysis.md) develops the plain-policy arrival–departure model.

Its workload is independent Poisson arrivals of rate lambda, independent exponential session durations of rate delta, and independent demands from a finite distribution pi(d). It starts after valid initialisation and treats event handling as instantaneous.

The state contains demand-type counts, h, and the reference totals. It distinguishes ordinary events, successful full attempts, and failures. This yields:

- expected duration T(S) and integrated utilisation Q_r(S) until the next full attempt;
- expected directly admitted arrivals within that interval;
- first-failure time zeta, its expected lifetime, and accumulated utilisation;
- finite-horizon and rolling measurements, operation counts, and aggregation across intervals.

The detailed document retains the mathematical derivations. Demand generation for experiments is specified separately; the theory allows a general finite demand law.

## 5. Extension and reserve control

### 5.1 Full allocation

Compute the unchanged base PDRF counts and level h. Fix an ascending order of base allocated dominant shares p_i ds_i, with user ID breaking ties.

Make one pass. For each user, grant at most one additional task if the resulting totals satisfy

```math
C_r+d_{ir}\le(1-\beta)R_r
\quad\text{for every }r,\qquad \beta\in[0,1).
```

Update totals after every successful extra. A non-fitting extra is skipped, and the pass continues.

The reserve limits extras; it does not reduce base counts to force an exact residual fraction. Later arrivals can consume the residual reserve.

Retain the pre-extra allocated dominant share of the last user granted an extra as c. If none receives an extra, c is undefined. Store the actual post-extension totals as departure-trigger references. Retain the unrounded base h.

### 5.2 Newcomers and the zero-reserve boundary

First calculate floor(h/ds_i). A zero or physically non-fitting base proposal triggers full recomputation. Otherwise the newcomer is eligible for one extra when c exists and its base allocated dominant share is at most c. Grant that extra only when it physically fits.

The comparison with c is made before the extra. If only the extra fails to fit, keep the feasible base proposal without triggering recomputation. Direct admission retains h, c, references, and incumbent counts.

At beta = 0 the extension protects no reserve target, although indivisible tasks and the one-pass limit can leave residual capacity. Zero reserve is a setting of the extension, not a separate algorithm. Plain DPDRF omits the extra pass and threshold altogether.

The base service test k >= 1 is checked before applying the extension. Each instantaneous extended allocation is either the base count or one more, giving

```math
h-ds_i<q_i\le h+ds_i.
```

Full extension costs O(nm + n log n), or O(n log n) for fixed resource count. Direct admission remains O(m).

## 6. DRF comparison policies

This section specifies the corrected comparators. The Python timing engine and the new C implementation omit the DRF departure-drop reset; replacement calibration and experiments remain pending.

### 6.1 Heap-based task assignment

Eligible users are ordered in a minimum heap by (allocated dominant share, unique user ID). IDs increase in arrival order; initial IDs follow input order. Ties therefore favour earlier IDs.

A processed arrival enters at zero allocation. Each assignment step selects the minimum, attempts one task, and reinserts the user with its updated share after success. A user whose next task does not fit moves to a blocked set and is reconsidered after resource releases. Her existing allocation is retained.

Arrivals can enter between iterative assignments. A zero-share newcomer precedes positive-share users at the next selection; it does not cancel an assignment already being computed. Direct DPDRF admission instead calculates a complete proposed task count without repeated heap selection.

### 6.2 Non-resetting DRF

Start initial filling from zero. Retain incumbent task counts until departure, and resume feasible heap assignments when resources are available. No full reset or reserved capacity is imposed after initialisation.

### 6.3 Resetting DRF

Use the same heap procedure. Outside an ongoing fill, a newcomer whose first task cannot fit triggers release of all allocations and filling from zero. Arrivals during filling join without restarting it.

**DRF has no departure-induced utilisation-drop reset.** A departure releases resources and wakes incremental filling; this already restores utilisation without discarding incumbent allocations. No capacity reserve is imposed.

### 6.4 Implementation and validation status

The [Python scheduling reference](experiments/incremental-drf-pilot/scheduling_reference.py) no longer applies the relative departure-drop test to DRF. The trigger remains exclusive to DPDRF. An instantaneous initial failure now reports undefined zero-duration utilisation as null rather than dividing by zero.

The [C implementation](implementations/c/README.md) ports both DRF policies, plain and extended DPDRF, and the shared event engine. It retains exact rational allocation arithmetic and integer heap ordering. Across 140 small deterministic comparisons, event/completion allocations, full-allocation records, resource integrals, per-user service, and operation counts match corrected Python.

These checks are not workload experiments or performance evidence. Native C timing coverage and calibration must be reviewed before approved replacement comparisons. Historical measurements used the earlier implementation and remain unchanged.

## 7. Numerical evaluation: established criteria and pending design

### 7.1 Independent temporal parameters

Plan two separate series:

- Vary mean session duration while keeping arrival rate fixed.
- Vary arrival rate while keeping the session-duration distribution fixed.

Choose ranges in relation to measured execution times of full allocation, iterative filling, and direct event handling. The expected population is lambda times mean session duration. Capacity handling, initial conditions, horizons, repetitions, and the timing protocol must therefore be settled before running.

The former one-second/one-minute mappings scaled arrivals and sessions together. They did not isolate a session-duration effect. The one-minute setting is removed altogether from the revised study.

Demand-spread, capacity/task-scale, and duration-heterogeneity series remain part of the protocol discussion. A fixed-mean duration mixture is distinct from changing mean session duration.

### 7.2 Demand generation and capacities

The recorded generator uses two resources and a grid G_d = 10^4. Choose a reference coordinate with equal probability. Draw integer magnitude ell in {1,...,G_d} with probability proportional to

```math
\exp\left[-\frac{(\ell/G_d-0.5)^2}{2\sigma^2}\right].
```

Assign ell to that coordinate and draw the other uniformly from {0,...,ell-1}. These are absolute integer demands. After capacity calibration, the selected reference coordinate need not remain dominant. Sigma controls the generating distribution, not the actual post-calibration dominant-share standard deviation.

For the initial pool, bisection chooses z = R_1/R_2 satisfying

```math
\sum_{i\in I_0}
\frac{d_{i1}-z d_{i2}}{\max(d_{i1},z d_{i2})}=0.
```

This makes the resource quantities required for one full subcycle iteration proportional to their respective capacities. Freeze the ratio and choose an absolute capacity scale. Actual dominant shares are computed from the resulting capacities.

The previous initial k0 and capacity multipliers are recorded historical settings. Their treatment under changing expected population is an open protocol decision.

### 7.3 Matched observations and timing

Within a comparison, policies receive identical declared demands, arrivals, session departures, capacities, and observation windows. Sessions continue to age while users wait.

The finite-computation clock must allow events during scheduling. DPDRF retains incumbents during a snapshot computation and applies net changes; DRF assigns tasks as individual computations complete. Event-dispatch semantics, pending-event handling, initial filling, and ties in physical time must be documented.

The revised calibration must cover the corrected executable operations on a common basis. Existing Python microbenchmarks are historical calibration data. Hardware switching, migration, and checkpoint costs remain separate from computation.

Report interval and total utilisation, actual buffers, directly served arrivals, service distributions, absolute waiting, unserved users, trigger-specific attempts, task operations, incomplete work, and censored lifetimes. A completed-only mean interval and attempt count divided by total observed time are different summaries when observation ends during an interval.

### 7.4 Evidence and application scope

Saved pilots, sweeps, tables, and plots remain available through the [experiment index](experiments/README.md). Comparative numerical conclusions must be revisited after implementation correction and approved replacement runs.

Potential multi-agent AI applications belong in the discussion: resource-distribution effects may matter where poorly served components limit a joint result. The study does not measure agent reliability or output quality.

Industry utilisation reports use different assumptions and remain [commercial context](docs/utilization-context.md), rather than matched scientific benchmarks.

## 8. Work status and source integration

The model foundations are recorded here and in the detailed analysis. [ROADMAP.md](ROADMAP.md) governs the remaining work.

The manuscript directory now contains the author's uploaded working copy, with separate related-work, discussion and conclusion files, renumbered main inputs, consolidated back matter, and adjusted DRF pseudocode placement. The earlier repository draft is archived as the AI-generated initial draft. Appendix notation alignment and the experimental corrections remain pending; the structural import preserves the author's text and existing numerical assets.

No workload execution, replay, calibration, public release, or manuscript submission is authorised by this documentation update.



