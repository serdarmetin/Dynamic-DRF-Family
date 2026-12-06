# DPDRF: system model, allocation mechanisms, and service

This document develops the model and mechanisms in the [4 December manuscript](manuscript/draft-04.12.2026/). The [28 November model notes](docs/archive/model-notes-2026-11-28.md) record the earlier development.

## 1. The allocation problem

A cluster can keep its resources highly utilised while serving some users poorly. In a changing pool, a user who acquires resources under light competition can retain them after demand increases. The resulting advantage is the **seniority effect**. It matters when later arrivals wait for their first task or receive smaller shares during their sessions.

Resetting DRF can redistribute the allocation when a newcomer would otherwise be blocked, but releasing and rebuilding the whole allocation costs scheduler time and interrupts tasks. Dynamic Precomputed Dominant Resource Fairness (DPDRF) uses PDRF to calculate a new target directly, keeps residual capacity available for arrivals, and applies only the changes in task counts when it recomputes. The reserve extension controls how much of the residual capacity a full allocation can use for extra tasks.

## 2. System model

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

A resource attaining the maximum is a dominant resource of user i. All shares are normalised by total fixed capacity.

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

The **admission buffer** is the residual resource capacity available to serve newcomers.

### 2.5 Service, response, and operational measurements

For a completed session,

```math
J_i=\int_{a_i}^{b_i}q_i(t)\,dt,
\qquad
\bar q_i=\frac{J_i}{\ell_i}.
```

J_i measures accumulated dominant-share service; average share measures allocation intensity. Waiting with zero tasks contributes zero. Each completed session contributes one observation, including sessions that receive zero service. The lower end of the distribution describes how much service the least-served users receive. Sessions still active when observation ends are recorded separately.

First-service waiting is elapsed absolute time from arrival to the first positive allocation. Users departing unserved are reported separately from observed waits among served users.

Scheduler computation is the work of making allocation decisions. Task starts and stops count the changes needed to apply those decisions. These counts measure changes in task allocations. The time a system would spend checkpointing, migrating, or switching execution contexts depends on the deployment.

## 3. Dynamic DRF comparison policies

### 3.1 Heap-based task assignment

Eligible users are ordered in a minimum heap by (allocated dominant share, unique user ID). IDs increase in arrival order; initial IDs follow input order. Ties therefore favour earlier IDs.

A processed arrival enters at zero allocation. Each assignment step selects the minimum, attempts one task, and reinserts the user with its updated share after success. A user whose next task does not fit moves to a blocked set and is reconsidered after resource releases. Her existing allocation is retained.

Arrivals can enter between iterative assignments. A zero-share newcomer precedes positive-share users at the next selection. An assignment already in progress completes before the newcomer can be considered. Direct DPDRF admission instead calculates a complete proposed task count without repeated heap selection.

### 3.2 DRF

Start initial filling from zero. Retain incumbent task counts until departure, and resume feasible heap assignments when resources are available. No full reset or reserved capacity is imposed after initialisation.

### 3.3 Resetting DRF (rDRF)

Use the same heap procedure. Outside an ongoing fill, a newcomer whose first task cannot fit triggers release of all allocations and filling from zero. Arrivals during filling join without restarting it.

In both DRF policies, departures release resources and make blocked users eligible for reconsideration. The reset in rDRF is triggered by an arrival.

## 4. Plain DPDRF

### 4.1 Full PDRF calculation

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

Round individual task counts down after computing the unrounded level $h$. The scheduler retains that level for subsequent admissions.

Feasibility follows from

```math
\sum_i p_i d_{ir}\le kS_r\le R_r.
```

### 4.2 Minimum service and the stopping condition

Capacity for at least one complete subcycle iteration means k >= 1. This is equivalent to every user receiving at least one task from the full PDRF calculation: every ratio ds*/ds_i is at least one, and a pivot receives floor(k) tasks.

Initialisation must satisfy this condition. The first later triggered computation with k < 1 is service-guarantee failure; observation stops before applying the failed allocation candidate.

This is an algorithmic service condition. It does not establish that every feasible allocation serving all users has become impossible. Existing positive allocations can remain feasible even when a fresh PDRF calculation fails its subcycle condition.

### 4.3 Stored state and direct admission

After a successful full allocation, retain:

- the allocation level h;
- each user's task count;
- residual quantities L_r;
- reference totals C_r^ref equal to the actual allocated quantities after that full allocation.

For newcomer i, propose floor(h/ds_i). Admit directly if that count is positive and its whole resource bundle fits the residual capacities. Incumbent counts, h, and reference totals remain unchanged.

A zero or non-fitting base proposal triggers full PDRF on the enlarged pool. A successful computation replaces h and the references.

An initially empty system initialises upon its first arrival. If a previously initialised pool empties, retain the last h and references; skip the departure trigger until users remain.

### 4.4 Departures and the relative-drop trigger

A departure releases its user's entire allocation. If survivors remain, full recomputation is triggered when

```math
C_r<(1-\varepsilon)C_r^{\mathrm{ref}}
\quad\text{for every }r\text{ with }C_r^{\mathrm{ref}}>0.
```

The retained setting is epsilon = 0.10: a strict relative drop exceeding 10% on every positive-reference resource, measured from the last full allocation. DPDRF uses this trigger because ordinary departures otherwise leave survivor counts unchanged.

Direct arrivals and ordinary departures do not reset references. Every successful full allocation does. A triggered failure stops observation without applying the failed allocation candidate.

### 4.5 Net allocation changes

For a successful recomputation, apply

```math
\Delta g_i=p_i-g_i,\qquad
N_{\mathrm{start}}=\sum_i[\Delta g_i]_+,\qquad
N_{\mathrm{stop}}=\sum_i[-\Delta g_i]_+.
```

Here [x]_+ = max(x,0), the newcomer's old count is zero, and departure recomputations include survivors only. Ordinary departure releases are counted separately.

Apply decreases before increases. This keeps intermediate resource totals bounded by the feasible final allocation. Tasks retained in both old and new allocations need not be interrupted.

### 4.6 Share bounds and cost

PDRF's fixed-pool discrepancy bounds compare its count p_i with the corresponding original DRF count:

```math
-1\le p_i-g_i^{\mathrm{DRF}}<\frac{ds^{\ast}}{ds_i}.
```

The rounding formula also gives

```math
h-ds_i<p_i ds_i\le h.
```

Plain DPDRF preserves the latter bound between full allocations: direct arrivals use the retained formula and departures leave surviving counts unchanged. The result assumes instantaneous event handling. Thus every active user is less than its own per-task dominant share below the largest current allocated dominant share. The level can change on recomputation; there is no historical-service offset.

Full PDRF requires O(nm) arithmetic work; a direct admission or ordinary departure requires O(m). For fixed m these are linear and constant time in n, respectively.

## 5. Extension and reserve control

### 5.1 Full allocation

Compute the unchanged base PDRF counts and level h. Fix an ascending order of base allocated dominant shares p_i ds_i, with user ID breaking ties.

Make one pass. For each user, grant at most one additional task if the resulting totals satisfy

```math
C_r+d_{ir}\le(1-\beta)R_r
\quad\text{for every }r,\qquad \beta\in[0,1).
```

Update totals after every successful extra. A non-fitting extra is skipped, and the pass continues.

The reserve determines the budget for additional tasks during the pass. Base counts are retained even if their resource use already exceeds that budget. Later arrivals can use the physical residual capacity.

Retain the pre-extra allocated dominant share of the last user granted an extra as c. If none receives an extra, c is undefined. Store the actual post-extension totals as departure-trigger references. Retain the unrounded base h.

### 5.2 Newcomers and the zero-reserve boundary

First calculate floor(h/ds_i). A zero or physically non-fitting base proposal triggers full recomputation. Otherwise the newcomer is eligible for one extra when c exists and its base allocated dominant share is at most c. Grant that extra only when it physically fits.

The comparison with c is made before the extra. If only the extra fails to fit, admit the feasible base proposal directly. The same user could have been skipped for an extra task during the original pass. Direct admission retains h, c, references, and incumbent counts.

At $\beta=0$, the extension uses the full physical capacity as the budget for extra tasks. Indivisible tasks and the one-pass limit can still leave residual capacity. Plain DPDRF is at the other extreme. It omits the extra pass and leaves all of the base residual capacity available for admissions.

The base service test k >= 1 is checked before applying the extension. Each instantaneous extended allocation is either the base count or one more, giving

```math
h-ds_i<q_i\le h+ds_i.
```

Full extension costs O(nm + n log n), or O(n log n) for fixed resource count. Direct admission remains O(m).

### 5.3 Worked example

Take capacities $(11,11)$ and two users with per-task demands $(4,2)$ and $(2,4)$. Both have $ds_i=4/11$, so one subcycle uses $(6,6)$. Then $k=11/6$, $h=2/3$, and each user receives one base task. A newcomer requesting $(4,4)$ per task has $ds_i=4/11$ and a one-task base proposal. Assume the user with demand $(4,2)$ comes first in the extension's tie order.

| Policy at the last full allocation | Residual capacity before arrival | Newcomer |
| --- | --- | --- |
| Plain DPDRF | $(5,5)$ | One task fits directly. |
| Extension with zero reserve | $(1,3)$ after the first user receives an extra task | The base proposal triggers a full recomputation. |
| Extension with an illustrative 10% reserve | $(5,5)$ because either extra task would exceed the $(9.9,9.9)$ budget | One task fits directly. |

## 6. Arrival–departure analysis

The [detailed analysis](docs/plain-policy-analysis.md) develops the plain-policy arrival–departure model.

Its workload is independent Poisson arrivals of rate lambda, independent exponential session durations of rate delta, and independent demands from a finite distribution pi(d). It starts after valid initialisation and treats event handling as instantaneous.

The state contains demand-type counts, h, and the reference totals. It distinguishes ordinary events, successful full attempts, and failures. This yields:

- expected duration T(S) and integrated utilisation Q_r(S) until the next full attempt;
- expected directly admitted arrivals within that interval;
- first-failure time zeta, its expected lifetime, and accumulated utilisation;
- finite-horizon and rolling measurements, operation counts, and aggregation across intervals.

The detailed document retains the mathematical derivations. The theory allows a general finite demand law.

## 7. What the results show about the model

### Utilisation and lower-end service

DRF retained incumbent allocations and achieved the highest mean utilisation in the main comparison. It also delivered weaker lower-end service to newcomers. Resetting DRF improved that part of the service distribution by letting newcomers compete for a rebuilt allocation. Its repeated heap assignments and task stops made that improvement costly.

DPDRF improved lower-end newcomer service relative to DRF and used less scheduler time than either DRF variant in the reported comparisons. Most newcomers could be admitted directly. Full recomputations applied net task-count changes, which kept task stops far below those of rDRF. With a 7.5% reserve, mean utilisation was within 0.3 percentage points of rDRF on each resource. Zero-reserve DPDRF achieved higher mean utilisation than rDRF on both resources, with variation across individual workload cases. The reserve lets an operator decide how much capacity to fill immediately and how much room to leave for admissions. [Manuscript results](manuscript/draft-04.12.2026/sections/07-results.tex)

### How seniority affects service over a session

Under DRF, shorter sessions can lose a larger fraction of their duration to first-service waiting. When session durations varied more at the same mean, short-lived users more often finished unserved and received weaker lower-end service than long-lived users. Both DPDRF settings and rDRF gave the two groups similar lower-end service in that comparison. After a surge in arrivals, incumbents under DRF had a larger advantage over newcomers than under either steady arrival rate. This illustrates why the competition a user faced when it acquired resources matters. [Manuscript discussion](manuscript/draft-04.12.2026/sections/08-discussion.tex)

The instantaneous share bounds describe allocations relative to the current retained level $h$. The session measures in Section 2.5 describe what those allocations deliver over time. Readjusting allocations can improve service to newcomers even though the scheduler tracks no balance of previously received service.

### When computation time matters

Rebuilding an allocation takes time. Resources released by rDRF are reassigned gradually during refill, so slower scheduler execution can reduce time-weighted utilisation. At the timescales studied, DPDRF's utilisation was comparatively stable across execution environments. The result illustrates why scheduler time, the number of task changes, and utilisation are measured separately. [Manuscript discussion](manuscript/draft-04.12.2026/sections/08-discussion.tex)

## References in this repository

- [Submitted manuscript source](manuscript/draft-04.12.2026/)
- [Scheduler implementations](implementations/README.md)
- [Experiment results and reproduction](experiments/README.md)
