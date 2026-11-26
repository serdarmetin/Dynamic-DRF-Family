# Dynamic Precomputed Dominant Resource Fairness

## Purpose and scope

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. A fitting arrival receives the allocation implied by the current target without changing incumbent allocations; departures replenish the buffer. A full allocation is recomputed when the newcomer cannot be served at that target, or after a departure when allocated utilization falls below the configured fraction of its post-recomputation reference on every referenced resource. The intended benefit is fewer recomputations and fewer task starts and stops at an acceptable utilization cost.

The system operates from valid initialization until the first full PDRF recomputation that cannot guarantee at least one task per active user. The analysis follows the transient process up to this stopping event.

Fairness is evaluated within each allocation interval. The model does not provide compensation for past allocations across full recomputations. Matched fresh-PDRF pilots assess the original buffering mechanism. The current direct comparator is non-preemptive incremental DRF with skipping, evaluated on identical arrival/departure traces. The experimental reserve extension is distinguished from the analytical core below.

Sections 1–2 define and analyze both the arrival insufficiency trigger and the departure utilization-drop trigger. The latter uses a fixed parameter, currently a 10% relative decrease. These analytical sections concern plain PDRF with floor-rounded arrivals. The later one-pass extension, reserved buffer, and pre-extra-share cutoff arrival rule are experimental variants; their identities and bounds are not silently substituted into the analytical derivations. No anticipatory trigger is used.

## Document structure

1. Operation and service guarantee.
2. Stochastic analysis up to the first service-guarantee failure.
3. Evaluation design.
4. Research status and remaining work.

## 1. Operation and service guarantee

### 1.1 Resources, users, and sessions

There are $m$ resource types with fixed capacities $R_r>0$, also denoted $B_r$ in the derivations.

User $i$ is active from arrival $a_i$ until departure $b_i$. During this session, the user specifies fixed Leontief constraints through a nonzero, nonnegative integer per-task demand vector $d_i$. The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated.

We assume that each allocated task continuously utilizes resources according to its user-declared Leontief demand vector. Reported utilization therefore represents modeled consumption under this assumption; discrepancies between declared demands and actual consumption are outside the model, and hardware consumption is not measured from task execution traces.

Use total system capacity to define dominant share everywhere:

```math
ds_i=\max_r\frac{d_{ir}}{R_r}>0.
```

The task count currently allocated to user $i$ is $g_i$, and residual capacity is $L_r=B_r-\sum_i g_i d_{ir}$. A departure releases the user's entire allocation. Allocations are constant between events.

### 1.2 Full PDRF allocation and minimum service

For a nonempty active set, define

```math
ds^{\ast}=\max_i ds_i,
\qquad
S_r=\sum_i\frac{ds^{\ast}}{ds_i}d_{ir},
\qquad
k=\min_{r:S_r>0}\frac{B_r}{S_r}.
```

The full allocation sets

```math
h=kds^{\ast},
\qquad
g_i=\left\lfloor k\frac{ds^{\ast}}{ds_i}\right\rfloor
=\left\lfloor\frac h{ds_i}\right\rfloor.
```

Keep $k$ unrounded and floor only the final task count. Feasibility follows from $\sum_i g_i d_{ir}\le kS_r\le B_r$.

The operating premise is capacity for at least one full round of subcycle iteration: $k\ge1$, equivalently $B_r\ge S_r$ for every resource. It guarantees at least one task per active user. A zero-task proposal does not satisfy positive service. The integer cost $\sum_i\lfloor ds^{\ast}/ds_i\rfloor d_{ir}$ can be smaller than $S_r$; covering that cost alone does not establish $k\ge1$ for this calculation.

Initialization must satisfy $k\ge1$. At a later full recomputation, failure of this condition is the stopping event defined in Section 2.7. Since the pivot's allocation is $\lfloor k\rfloor$, $k\ge1$ is equivalent to every user receiving at least one task from this full PDRF allocation. A failed check does not imply that one task per user is physically infeasible under a different allocation rule.

### 1.3 Event rules

1. **Initialization.** Run a full PDRF allocation for the initial nonempty set. Store $h$, the current task counts, the residual vector, and the allocated resource totals $C_r^{\mathrm{ref}}$ as the post-allocation references. If the system begins empty with no target, initialize at its first arrival.
2. **Arrival.** For newcomer $i$, calculate $\lfloor h/ds_i\rfloor$. If this count is positive and its resource demand fits $L_r$ for every $r$, assign it and keep the incumbent counts and $h$.
3. **Recomputation.** If the newcomer cannot be served by that rule, calculate full PDRF for the enlarged user set. If $k\ge1$, apply the allocation, replace $h$ and the task counts, and reset $C_r^{\mathrm{ref}}$ to the resulting allocated totals. If $k<1$, record the first service-guarantee failure and stop observation without applying that allocation. No rejection, waiting, or capacity-expansion policy after failure is needed for this stopped model.
4. **Departure.** Remove the user and release their entire allocation. If users remain, test whether $C_r<(1-\varepsilon)C_r^{\mathrm{ref}}$ for every resource with positive reference, with current $\varepsilon=0.10$. If so, attempt full PDRF on the survivors, applying a successful allocation and resetting the target and references; stop without applying a failed $k<1$ calculation. Otherwise retain the incumbent counts, target, and references. Skip the trigger when the system empties and retain the target and references for later arrivals.

Apply a full recomputation through $\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}$, with the newcomer's old count equal to zero at an arrival and only surviving users included after a departure. Release decreases before starting increases. Tasks retained by incumbents can continue undisturbed in the model.

### 1.4 Fairness within an allocation interval

Until the next full recomputation, the event rules preserve $g_i=\lfloor h/ds_i\rfloor$. Therefore, with $q_i=g_i ds_i$,

```math
h-ds_i<q_i\le h.
```

Each active user is less than one of their own tasks' dominant share behind the largest currently allocated dominant share. The target may change at each full allocation; this statement does not compare cumulative service across intervals.

## 2. Stochastic analysis

This analysis holds $B_r$ fixed and uses the share definition in Section 1. Here $B_r=R_r$. It first describes intervals ending at the next recomputation attempt, then connects successful attempts until the first service-guarantee failure. Time zero is a valid post-initialization state; initialization costs are recorded separately.

### 2.1 Arrival and departure model

Arrivals form a Poisson process with rate $\lambda>0$. Sessions have independent exponential durations with departure rate $\delta>0$ and mean $\tau=1/\delta$. Demand vectors are independent draws, independent of arrivals and session durations, and remain fixed during a session. Departures release the entire allocation. Allocation changes are instantaneous in this stochastic model; computation and execution costs are evaluated separately.

### 2.2 Integer demand generation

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

### 2.3 State, references, and arrival fit

The state $S$ consists of active demand counts, target $h$, and reference allocation vector $C^{\mathrm{ref}}$. Current task counts and residuals are determined by these data:

```math
g(d;h)=\left\lfloor\frac h{ds(d)}\right\rfloor,\qquad
C_r(S)=\sum_d n_d g(d;h)d_r,\qquad
L_r(S)=B_r-C_r(S).
```

Here $n_d$ is the active count of demand type $d$. At every successful full allocation, set $C_r^{\mathrm{ref}}=C_r$ after applying the new counts. Between full allocations retain both $h$ and $C^{\mathrm{ref}}$, including when the system temporarily empties. A fitting arrival changes neither reference.

The permitted relative decrease is a fixed parameter $\varepsilon\in(0,1]$; the current policy uses $\varepsilon=0.10$. Define $\mathcal R_{\mathrm{ref}}(S)=\{r:C_r^{\mathrm{ref}}>0\}$. After user $i$ departs, first form $S^{-i}$ by removing that user while retaining the old target and references. The departure triggers full PDRF precisely when

```math
n(S^{-i})>0,\qquad
C_r(S^{-i})<(1-\varepsilon)C_r^{\mathrm{ref}}
\quad\text{for every }r\in\mathcal R_{\mathrm{ref}}(S).
```

This uses the post-departure allocation and a strict relative decrease on every referenced resource, not an absolute utilization threshold. For the two-resource pilot, both references are positive and the exact check is $10C_r(S^{-i})<9C_r^{\mathrm{ref}}$ for both resources. Resources with zero reference are ignored, matching the saved implementation. The reference set is nonempty because every successful full allocation serves a nonempty set with nonzero demands. Setting $\varepsilon=1$ disables departure triggers and recovers the original arrival-triggered policy.

A newcomer is served without recomputation when its positive task bundle fits:

```math
A(h,L)=\{d\in\mathcal D:
g(d;h)\ge1,\quad g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```

When placement already guarantees positive service, the count condition is redundant; it introduces no separate probability factor. Let $S^{+d}$ denote the state after a fitting arrival. Every arrival outside $A(h,L)$ triggers full recomputation.

#### Finite state representation

Identical demand types need no user identities under independent exponential sessions: type $d$ departures occur at rate $n_d\delta$, and arrivals at rate $\lambda\pi(d)$. Grouping is an analytical device, not an implementation requirement. Include any initial demand types absent from the arrival support with zero arrival probability.

Every live user holds a positive integer amount of at least one resource, so

```math
n(S)=\sum_d n_d\le N,\qquad
N=\left\lfloor\sum_r B_r\right\rfloor.
```

Finite demand support and bounded counts give finitely many compositions. Each successful full allocation determines $h$ and $C^{\mathrm{ref}}$ from one such composition. Thus the reference-augmented state space is finite. Reference values cannot be reconstructed from the current target alone: different compositions can yield the same target and different rounded totals. This state augmentation is needed for the trigger, although implementation only stores one reference total per resource.

### 2.4 Event classes and recomputation intensity

Write $\mathcal C_A(S)$ and $\mathcal F_A(S)$ for arrival types outside $A(h,L)$ whose full PDRF calculation succeeds or fails:

```math
\mathcal C_A(S)=\{d\notin A(h,L):k(S,d)\ge1\},
\qquad
\mathcal F_A(S)=\{d\notin A(h,L):k(S,d)<1\}.
```

For $d\in\mathcal C_A(S)$, let $\Phi_A(S,d)$ be the successful post-allocation state, with its new target and references. A failed calculation is not applied.

Partition possible departing users into $\mathcal D_0(S)$ (no trigger), $\mathcal D_s(S)$ (trigger and $k\ge1$ on the remaining set), and $\mathcal D_f(S)$ (trigger and $k<1$). An empty remaining set belongs to the no-trigger case. For a successful triggered departure, $\Phi_D(S,i)$ is the full allocation on the survivors, including reset references. Failure at either trigger is retained in the definition because the policy checks $k$ at every full attempt. Existing positive rounded service alone does not certify the full subcycle criterion for a changed demand set.

The total event intensity remains $q(S)=\lambda+n(S)\delta$. The attempt intensities are

```math
a_A(S)=\lambda[1-p(h,L)],\qquad
a_D(S)=\delta\bigl(|\mathcal D_s(S)|+|\mathcal D_f(S)|\bigr).
```

The next-event probabilities are $\lambda p/q$ for a buffered arrival, $a_A/q$ for an arrival attempt, $\delta|\mathcal D_0|/q$ for an ordinary departure, and $a_D/q$ for a departure attempt. Their sum is one.

For any state function $f$, define two unnormalized continuation operators:

```math
(\Omega f)(S)=
\lambda\sum_{d\in A(h,L)}\pi(d)f(S^{+d})
+\delta\sum_{i\in\mathcal D_0(S)}f(S^{-i}),
```

```math
(\Gamma f)(S)=
\lambda\sum_{d\in\mathcal C_A(S)}\pi(d)f(\Phi_A(S,d))
+\delta\sum_{i\in\mathcal D_s(S)}f(\Phi_D(S,i)).
```

$\Omega$ continues within the same allocation interval; $\Gamma$ continues the lifetime after a successful full allocation. Sums over users can equivalently be grouped by demand type with multiplicity $n_d$.

The residual drift from ordinary events is

```math
\delta\sum_{i\in\mathcal D_0(S)}g_i d_{ir}
-\lambda\sum_{d\in A(h,L)}\pi(d)g(d;h)d_r.
```

For a successful departure attempt the whole event changes residuals by $L_r(\Phi_D(S,i))-L_r(S)$, including the initial release. For a successful arrival attempt use $L_r(\Phi_A(S,d))-L_r(S)$. Add these changes times their event rates to obtain the live-event drift. Failed attempts are stopping events; no failed candidate allocation is applied.

### 2.5 Time, utilization, and arrivals within an allocation interval

Let $\theta$ be time to the next full recomputation attempt, triggered by either event type. Define

```math
T(S)=\mathbb E_S[\theta],\qquad
Q_r(S)=\mathbb E_S\!\left[\int_0^\theta u_r(X(s))\,ds\right],
\qquad
u_r(S)=C_r(S)/B_r.
```

Both have units of time. Integrate the pre-event allocation up to the terminal event; the allocation following that attempt belongs to the next interval if it succeeds.

Condition on the exponentially distributed next-event time, whose mean is $1/q(S)$, and its event class. Ordinary events continue; either attempt ends the interval. Hence

```math
\boxed{q(S)T(S)=1+(\Omega T)(S),\qquad
q(S)Q_r(S)=u_r(S)+(\Omega Q_r)(S).}
```

The reference vector is part of each destination state in these equations.

#### Finiteness and bounds

From any live state, $N+1$ consecutive arrivals without departures must trigger an attempt. Before that attempt, each next event is an arrival with conditional probability at least $a=\lambda/(\lambda+N\delta)$. Put $\beta=a^{N+1}>0$. Each block of at most $N+1$ events therefore has conditional probability at least $\beta$ of reaching an attempt. Every holding time has mean at most $1/\lambda$, giving

```math
\frac1{q(S)}\le T(S)\le\frac{N+1}{\lambda\beta}<\infty,
\qquad 0\le Q_r(S)\le T(S).
```

An earlier departure attempt can only shorten this time. The former lower bound $1/\lambda$ does not apply: an interval may now end before any arrival. The block bound establishes finiteness, not a useful numerical estimate. The finite interval equations have unique solutions. With $M=\mathrm{diag}(q)-\Omega$ as a matrix on live states, $T=M^{-1}\mathbf1$ and $Q_r=M^{-1}u_r$.

#### Arrival accounting at the terminal event

Let $e_A(S)$ be the probability that the next attempt is arrival-triggered. Conditioning on the next event gives

```math
q(S)e_A(S)=a_A(S)+(\Omega e_A)(S).
```

Every arrival before the terminal event is buffer-served; the terminal event contributes one further arrival precisely when it is arrival-triggered. Stopping the compensated Poisson arrival count is valid because $\mathbb E\theta<\infty$. Thus

```math
\boxed{A_{\mathrm{buf}}(S)=\lambda T(S)-e_A(S).}
```

Equivalently $qA_{\mathrm{buf}}=\lambda p+\Omega A_{\mathrm{buf}}$. The original formula $\lambda T-1$ is recovered only when departure triggers are disabled. Departures that replenish the buffer are already represented in the state evolution.

### 2.6 Applied task changes at full attempts

For a successful arrival attempt, count the newcomer with old allocation zero:

```math
C_{A,+}(S,d)=g_{\mathrm{new}}'
+\sum_{i\ \mathrm{incumbent}}[g_i'-g_i]_+,\qquad
C_{A,-}(S,d)=\sum_{i\ \mathrm{incumbent}}[g_i-g_i']_+,
```

where $[x]_+=\max(x,0)$. For a successful departure attempt, compare allocations only on survivors:

```math
C_{D,+}(S,i)=\sum_{j\ne i}[g_j'-g_j]_+,\qquad
C_{D,-}(S,i)=\sum_{j\ne i}[g_j-g_j']_+.
```

The departing user's release is an ordinary departure operation and is excluded from recomputation costs. Initial assignments and fitting-arrival starts are also excluded. Release decreases before starting increases; retained tasks can continue undisturbed in the model.

Define the successful-recomputation operation rates

```math
r_\pm(S)=
\lambda\sum_{d\in\mathcal C_A(S)}\pi(d)C_{A,\pm}(S,d)
+\delta\sum_{i\in\mathcal D_s(S)}C_{D,\pm}(S,i).
```

Let $V_\pm(S)$ be expected applied starts/stops at the next attempt, zero if it fails. Then

```math
q(S)V_\pm(S)=(\Omega V_\pm)(S)+r_\pm(S).
```

A failed candidate allocation incurs no applied recomputation operations, but its computation is counted. At a departure failure, the user's departure has already occurred; no further changes or shutdown operations after stopping are included.

### 2.7 First service-guarantee failure and finite lifetime

Start from a valid post-initialization state $S_0$. Let $\dagger$ be absorbing failure, and let $\zeta$ be the first event time at which a triggered full PDRF calculation has $k<1$. This includes both trigger types. Observe allocations on $[0,\zeta)$.

A buffer-served arrival is not followed by a hypothetical static-PDRF test: it already receives positive feasible service. A trigger itself is not failure. A failed full PDRF calculation need not imply physical infeasibility of one task per user under another allocation. If initialization fails, lifetime is zero; otherwise initialization costs are separate.

#### Almost-sure absorption

Whatever successful recomputations occur, $N+1$ consecutive arrivals with no departures must force failure: more than $N$ positive-service users cannot fit. The conditional event-block probability is at least $\beta$ from Section 2.5, uniformly over the reference-augmented live states. Therefore

```math
\Pr_S(\zeta<\infty)=1,\qquad
\frac1{q(S)}\le\mathcal T(S):=\mathbb E_S[\zeta]
\le\frac{N+1}{\lambda\beta}<\infty.
```

This does not require independent blocks. The same block argument bounds event-count tails geometrically and establishes finite second moments. The lower bound again uses the first event time, since a departure may trigger failure.

#### Generator, moments, and survival

For a live-state function $f$, the killed generator is

```math
Gf=\Omega f+\Gamma f-qf.
```

All arrival and departure destinations, including reset references, are included through the two operators. Define failure intensities

```math
b_A(S)=\lambda\sum_{d\in\mathcal F_A(S)}\pi(d),\qquad
b_D(S)=\delta|\mathcal D_f(S)|,\qquad b=b_A+b_D.
```

Transitions to failure have zero continuation, and $G\mathbf1=-b$. Conditioning on the first event gives

```math
q(S)\mathcal T(S)=1+(\Omega\mathcal T)(S)+(\Gamma\mathcal T)(S),
```

and, for $\mathcal T_2(S)=\mathbb E_S[\zeta^2]$,

```math
q(S)\mathcal T_2(S)=
2\mathcal T(S)+(\Omega\mathcal T_2)(S)+(\Gamma\mathcal T_2)(S).
```

Because absorption occurs from every reachable live state, $-G$ is invertible:

```math
\mathcal T=(-G)^{-1}\mathbf1,\qquad
\mathcal T_2=2(-G)^{-2}\mathbf1,\qquad
\mathrm{Var}_S(\zeta)=\mathcal T_2(S)-\mathcal T(S)^2.
```

Let $e_S$ select the initial state and $\mathbf1$ be the ones vector. Survival and failure density are

```math
s_S(t)=\Pr_S(\zeta>t)=e_S e^{Gt}\mathbf1,\qquad
f_S(t)=e_S e^{Gt}b.
```

The probabilities of eventual failure at an arrival or departure are respectively

```math
F_A=(-G)^{-1}b_A,\qquad F_D=(-G)^{-1}b_D,\qquad
F_A+F_D=\mathbf1.
```

The state system can be too large to enumerate in practice; finiteness supplies an exact characterization, not an implementation requirement.

### 2.8 Lifetime utilization, counts, and operations

Let $\mathcal Q_r(S)$ be expected accumulated utilization up to $\zeta$. The lifetime first-event equation replaces the constant $1$ by $u_r(S)$, so

```math
(-G)\mathcal Q_r=u_r,\qquad
0\le\mathcal Q_r(S)\le\mathcal T(S).
```

For finite horizon $t$,

```math
D_S(t)=\mathbb E_S[\min(\zeta,t)]
=\int_0^t e_S e^{Gs}\mathbf1\,ds,\qquad
Y_{r,S}(t)=\mathbb E_S\!\left[\int_0^{\min(\zeta,t)}
u_r(X(s))\,ds\right]
=\int_0^t e_S e^{Gs}u_r\,ds.
```

$Y_{r,S}(t)/D_S(t)$ is pooled duration-weighted utilization across independent runs; $\mathcal Q_r(S)/\mathcal T(S)$ is its complete-lifetime counterpart. Neither is the expected individual-run ratio. Include only actual pre-failure operating duration, without post-failure idle time.

#### Trigger-specific recomputation counts

Define successful attempt rates

```math
r_{A,s}(S)=\lambda\sum_{d\in\mathcal C_A(S)}\pi(d),\qquad
r_{D,s}(S)=\delta|\mathcal D_s(S)|.
```

Expected successful counts and buffered-arrival counts solve

```math
(-G)\mathcal N_A=r_{A,s},\qquad
(-G)\mathcal N_D=r_{D,s},\qquad
\mathcal N=\mathcal N_A+\mathcal N_D,\qquad
(-G)\mathcal A_{\mathrm{buf}}=\lambda p.
```

There is exactly one final failed attempt. Expected full attempts are $\mathcal N+1$, split as $\mathcal N_A+F_A$ and $\mathcal N_D+F_D$ by trigger. The corrected lifetime arrival identity is

```math
\boxed{\mathcal A_{\mathrm{buf}}(S)+\mathcal N_A(S)+F_A(S)
=\lambda\mathcal T(S).}
```

Only arrival-triggered attempts count as arrivals. It would be incorrect to substitute total $\mathcal N$ or to assume the final attempt is an arrival.

As a second accounting check, let $\mathcal D_{\mathrm{ord}}=(-G)^{-1}(\delta|\mathcal D_0|)$ be expected nontriggering departures and let $\mathcal H=(-G)^{-1}n$ be expected integrated live population. Then

```math
\mathcal D_{\mathrm{ord}}+\mathcal N_D+F_D=\delta\mathcal H.
```

These stopping identities follow from the compensators of the arrival and departure counts; bounded population and finite expected lifetime ensure integrability.

#### Applied operations and computation costs

Expected applied starts/stops over the lifetime satisfy

```math
(-G)\mathcal V_\pm=r_\pm.
```

The pooled mean operations per successful full recomputation is $(\mathcal V_++\mathcal V_-)/\mathcal N$ when $\mathcal N>0$. Pooled successful and attempted recomputation rates are $\mathcal N/\mathcal T$ and $(\mathcal N+1)/\mathcal T$. These are lifetime ratios, not averages of individual-run ratios. A run with no successful full recomputation has no per-success mean.

If $c_A(S,d)$ and $c_D(S,i)$ are costs of full attempts, including failed ones, define

```math
r_{\mathrm{comp}}(S)=
\lambda\sum_{d\notin A(h,L)}\pi(d)c_A(S,d)
+\delta\sum_{i\in\mathcal D_s(S)\cup\mathcal D_f(S)}c_D(S,i).
```

Then expected total computation cost is $(-G)^{-1}r_{\mathrm{comp}}$. These costs do not advance the stochastic clock without an additional execution-delay model.

### 2.9 Combining intervals through expected visits

Let $\mathcal E$ be reachable post-initialization and successful post-recomputation states, including their references. For destination $S'\in\mathcal E$, let $J_{S'}(x)$ be the probability that the next full attempt succeeds and produces $S'$, starting from intermediate state $x$. First-event conditioning gives

```math
q(x)J_{S'}(x)=(\Omega J_{S'})(x)
+\lambda\sum_{d\in\mathcal C_A(x)}
\pi(d)\mathbf1_{\{\Phi_A(x,d)=S'\}}
+\delta\sum_{i\in\mathcal D_s(x)}
\mathbf1_{\{\Phi_D(x,i)=S'\}}.
```

Define $P(S,S')=J_{S'}(S)$. Its row sum is one minus the probability that the next attempt fails. From an initial row distribution $\eta$ on $\mathcal E$, expected numbers of interval starts are

```math
\omega=\eta+\omega P=\eta(I-P)^{-1}.
```

Almost-sure failure with finite expected event count makes the inverse well defined. $\omega$ gives the expected number of visits to each post-allocation state before failure. The original aggregation identities remain valid with the revised interval quantities:

```math
\mathbb E_\eta[\zeta]=\sum_S\omega(S)T(S),\qquad
\mathbb E_\eta\!\left[\int_0^\zeta u_r(X(s))\,ds\right]
=\sum_S\omega(S)Q_r(S),
```

```math
\mathbb E_\eta[\text{applied recomputation operations}]
=\sum_S\omega(S)[V_+(S)+V_-(S)],
```

```math
\mathbb E_\eta[\text{full attempts}]=\sum_S\omega(S),\qquad
\mathbb E_\eta[\text{successful full recomputations}]
=\sum_S\omega(S)-1.
```

Both trigger types now end intervals. The last interval ends in failure.

### 2.10 Rolling utilization on surviving windows

For a window of duration $W$ completed at time $t\ge W$ before failure,

```math
\bar u_r(t;W)=
\frac1W\int_{t-W}^t u_r(X(s))\,ds
=1-\frac1{WB_r}\int_{t-W}^t L_r(s)\,ds,
\qquad t<\zeta.
```

For its expectation among runs surviving to the window endpoint, let $\mathrm{diag}(u_r)$ be the diagonal matrix of live-state utilization values. Then

```math
\boxed{
\mathbb E_S[\bar u_r(t;W)\mid\zeta>t]
=
\frac{
\displaystyle\int_{t-W}^t
e_S e^{Gs}\mathrm{diag}(u_r)
e^{G(t-s)}\mathbf1\,ds
}{
W\,s_S(t)
}.
}
```

The integrand first reaches the state at time $s$, weights its utilization, and then requires survival from $s$ to $t$. This is explicit conditioning of a measurement on a completed pre-failure window; it does not alter the arrival process or restart failed runs. Report survival probability $s_S(t)$ alongside this conditional utilization, since the surviving runs can be a selected subset.

For unconditional stopped-horizon utilization, use $Y_{r,S}(t)$ and $D_S(t)$ from Section 2.8. Replacing a conditional residual expectation by an unconditional one would mix different observation conventions.


## 3. Evaluation design

### 3.1 Workloads and observation scope

Use the same demand and session trace for all compared policies. Fresh static PDRF at every event is an earlier diagnostic baseline. The current comparator continually assigns feasible tasks in ascending current allocated dominant share, skips non-fitting users, retains incumbent allocations, and resumes after arrivals or resource releases; it performs no preemption or full redistribution. Each algorithm is observed from valid initialization until its own first service-guarantee failure. Compare lifetimes separately. For utilization, computation, and allocation comparisons on a common trace, also use a common observation horizon ending at the earliest applicable service-guarantee failure time and any prescribed experiment end. DPDRF variants need not fail at the same event. Incremental DRF instead permits waiting, which must be measured explicitly; it has no equivalent full-subcycle failure test. All existing direct-comparison pilots start with 200 users, rather than an empty system.

The analytical model uses Poisson arrivals and independent exponential sessions. Use controlled synthetic integer demands with adjustable dominant-share spread, and trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating demand effects. To study session-duration variability, vary its distribution separately while holding the mean fixed; the exponential-session state equations do not automatically apply to those alternatives.

Specify the valid initial state or initial-state distribution. Runs with failed initialization have lifetime zero and should be reported separately from runs initialized successfully. An externally imposed experiment end censors a still-operating run; it is not a service-guarantee failure.

Completed pilots and their retained outputs are indexed in the [experiment overview](experiments/README.md). Broader numerical evaluation and comparison with the analytical state equations remain to be carried out. The finite systems in Section 2 specify exact analytical targets for small instances; simulation may be necessary when enumerating states is too expensive.

### 3.2 Measures and averaging conventions

- **Lifetime and survival.** Estimate first service-guarantee failure time, its mean and variance, and survival probability at observation horizons. A failed PDRF guarantee does not necessarily imply physical infeasibility of positive service under another rule.
- **Residual-buffer use.** Record arrivals served at the current target without recomputation. A zero-task proposal is not successful service.
- **Utilization.** Weight allocated capacity by duration. Record rolling windows completed before failure; if averaging only over surviving runs, also report survival probability. Pooled stopped-duration utilization and mean per-run utilization are distinct statistics.
- **Per-user service.** Record $J_i=\int_{a_i}^{b_i}g_i(t)ds_i\,dt$ and the session-average share $\bar q_i=J_i/(b_i-a_i)$, counting waiting as zero service. Report the actual minimum among completed users. The primary accumulated-service distribution gives equal weight to each completed user; duration-weighted quantiles are a distinct secondary measure and must not be described as user percentiles. Session-average service and pooled time-weighted service remain separate statistics. Separate incomplete sessions and identify simultaneous initial users. This is an empirical temporal-service comparison, not a temporal max-min theorem.
- **Waiting.** Report the ordinary absolute mean time to first service among served users, including zero waits, and separately the conditional positive-wait distribution and count of users departing unserved. Do not duration-weight the waiting-time mean.
- **Computation.** Count successful full recomputations and total full attempts separately. The latter includes the final failed attempt. Separate arrival and departure triggers, and record which type caused failure. Record their computation times. Initialization is separate.
- **Task operations.** Count starts and stops separately. Initialization starts equal its full assignment. At each successful subsequent full recomputation, count $\sum_i|\Delta g_i|$, including the newcomer with old count zero at an arrival and only survivors at a departure. Exclude operations caused directly by fitting arrivals or departures from this per-recomputation measure. The failed allocation is not applied, and post-failure shutdown operations are outside scope. A run with no successful subsequent recomputation has no per-success mean.

For aggregation across runs, divide total accumulated utilization by total observed operating duration. Divide total recomputation task operations by the total number of successful subsequent recomputations for the pooled per-success mean. Neither pooled statistic is generally the arithmetic mean of the corresponding per-run ratios.

The identity $\mathcal A_{\mathrm{buf}}+\mathcal N_A+F_A=\lambda\mathcal T$ checks lifetime arrival accounting. Departure-triggered attempts do not count as arrivals. The arrival-only expression is recovered when departure triggers are disabled. Static task-count agreement with DRF is not itself a measurement of unused resources.

The intended outcome is to identify operating regimes where buffering reduces computation and task changes at an acceptable utilization cost and to characterize how long the service guarantee lasts. Residual capacity can be useful even when it appears as underallocation in a static snapshot. The formulas in Section 2 use fixed capacities $B_r=R_r$.

### 3.3 Synthetic experiment protocol

The main numerical series uses two resources. A separate one-resource screening experiment respects the published continuous competitor's arrival–departure setting. Generate declared integer demands first, then calibrate the capacity ratio by iterative bisection to match the ratio of aggregate normalized demands. A common capacity multiplier controls the initial subcycle count without changing dominant-share ratios. Report actual dominant-share mean, standard deviation, and coefficient of variation after calibration; reference generation parameters alone do not describe the final shares.

First map capacity to the resulting residual vector for a fixed demand set. Compare settings just above and below successive pivot-task boundaries, applying floors only after scaling user ratios. Measure buffers directly: task-count thresholds make residual capacity nonmonotone in capacity.

Next compare dynamic policies on matched arrival and session traces. Record both interval-level and total observed-time utilization, their variation, task changes, and full-attempt frequency. Over the same complete intervals, attempt frequency is reciprocal to mean interval duration. With unfinished intervals, attempts divided by total observed duration and the completed-only mean are different summaries.

Use separate series for dominant-share spread, varying arrival and session parameters within each series, then summarize representative spread regimes. Assess higher initial pivot-task regimes in pilots before choosing their range. Trace-informed evaluation is deferred to a second stage; declared task demands remain the allocation inputs.

The [experiment overview](experiments/README.md) provides the consolidated numerical checkpoint and links to individual protocols, data, figures, and reproduction commands. Historical reports retain their original observation horizons.

### 3.4 Departure-threshold setting and existing pilots

After a departure, attempt full PDRF when both resources have fallen below 90% of their respective allocated utilization immediately after the last successful full allocation. At fixed capacity this is checked exactly as $10C_r<9C_r^{\mathrm{ref}}$ for each demanded resource. Reset references after every successful full allocation, including arrival-triggered allocations. Skip an empty system. Retain the original arrival trigger and stop before applying any failed $k<1$ allocation.

The 10% relative-drop threshold remains the current numerical setting. Section 2 keeps it parameterized; no threshold optimization is needed to state the equations. Threshold optimality and general performance remain open.

Historical reports distinguish the original arrival-only trajectories from the departure-triggered pilot. The general equations now cover the latter, including both trigger types, reference resets, and trigger-specific counting. The original equations are the special case with departure triggers disabled.

A [literature comparison of utilization metrics](docs/utilization-context.md) distinguishes allocation occupancy, packing density, and measured consumption. It places the pilot in context without treating those metrics as interchangeable industry targets.

## 4. Research status and remaining work

### 4.1 Current checkpoint

**26 November non-resetting follow-up.** The [three-policy comparison](experiments/incremental-drf-pilot/timing-nonreset-results/README.md) adds finite-time non-resetting DRF using the same saved calibrations and workload traces at 1×/2×/4× capacities. All six zero-cost runs reproduce the original incremental-DRF allocations and integrals. Non-resetting DRF preserves high utilization across capacities, with no full reset or scheduler-induced task stop after initialization. At 4× and one-second sessions it uses 4.86% modeled controller time and achieves 99.17%/97.30% utilization; resetting DRF uses 40.02% and achieves 82.95%/76.70%; DPDRF uses 0.188% and achieves 92.65%/85.69%. DPDRF's fifth-percentile accumulated service is 84.9% higher than non-resetting DRF's in that scenario, without universal max-min dominance. Mean non-resetting waits remain small in the tested regimes. Thus repeated release/refill explains the prior utilization decline; iterative DRF itself has not been shown unable to keep up. Retain all three policies and their utilization, service and interruption trade-offs when interpreting this checkpoint.

**26 November capacity-scaling follow-up.** The [scaled timing pilot](experiments/incremental-drf-pilot/timing-capacity-results/README.md) reuses the baseline and adds 2×/4× capacities (initial k = 3/6) on identical demands and two matched trace prefixes. DRF full-fill work grows with allocated task counts while the measured extended-PDRF calculation stays near 1 ms. Under one-second mean sessions, DPDRF exceeds this resetting-DRF comparator's utilization at both larger tested capacities; under one-minute mean sessions, DRF retains higher utilization. Lower accumulated-service percentiles also improve for DPDRF at 4×/one-second, without a universal max-min guarantee. The effect is repeated release/refill downtime, not an observed event-processing backlog. Actual buffers are not fixed at exactly 7.5%: the reserve limits extension extras only. The report retains zero-cost controls, raw data, calibrated costs, checks and all policy limitations. No further workload sweep is implied by these results.

**26 November update.** The [capacity pilot](experiments/incremental-drf-pilot/capacity-sensitivity-results/README.md) supports fixing initial k = 1.5; the near-minimum 1.001 setting failed early in all four traces. The [timing-aware pilot](experiments/incremental-drf-pilot/timing-aware-results/README.md) now implements the agreed interruptive comparator: DRF reserves no buffer, releases all allocations on a non-fitting arrival outside filling, and incorporates events while filling from zero. DPDRF retains incumbents during snapshot calculation and applies net changes. Two matched 10-unit prefixes use calibrated Python costs with zero-time controls and explicit one-second/one-minute session scales. Repeated controller work and switching are much lower for DPDRF under these rules, but single-fill DRF is slightly faster at 200 users and baseline capacity and DRF retains higher utilization. No DRF throughput failure is demonstrated. These delayed variants are distinct from the analytical core and historical non-preemptive comparator. Raw data, figure, timing assumptions, and checks are in the report. Heterogeneous-duration experiments and broad sweeps remain unrun.

The analytical core specifies both triggers and transient performance up to first service-guarantee failure, without a stationary-distribution assumption. Interval rewards, survival and lifetime moments, expected visits, and stopped-time utilization are derived in Section 2. [Focused finite-state checks](analysis/validate_departure_equations.py) validate accounting and renewal identities on one- and two-resource toy instances. Broader validation remains open.

The [25 November checkpoint](docs/checkpoint-2026-11-25.md) consolidates the incremental-DRF comparison, buffer audit, empirical sizing, extended-PDRF pilots, and the current cutoff-arrival reserve search. Four matched trajectories at one demand/capacity regime show stronger lower-end session-average service under DPDRF, alongside lower total utilization than non-preemptive incremental DRF. Extended DPDRF with a 5% reserve attained 92.99% / 85.13% utilization, against 85.92% / 79.31% for ordinary DPDRF and 99.50% / 98.37% for incremental DRF. These observations establish a tradeoff, not general superiority. All observed DPDRF lifetimes remain censored.

The selected experimental family uses one full-allocation extension pass with a configurable reserve, and the last successful extra task's **pre-extra** dominant share as the newcomer cutoff. Nearest-integer arrivals are superseded. The unreserved extension is retained as a historical result and is not a current candidate. The subsequent [reserve refinement](experiments/incremental-drf-pilot/reserve-refinement-results/README.md) reports six tested levels (2.5%, 4%, 5%, 6%, 7.5%, 10%) with regressions and a duration-matched post-full/rolling utilization decomposition. Reserve remains a **use-case-dependent parameter**; the previously proposed 4% is illustrative, not an agreed default. Keep controller CPU, task starts, and task stops as separate cost components. Further reserve exploration is paused. **The remaining experiments use a fixed 7.5% reserve**, as agreed on 25 November 2026; this experimental setting does not prescribe a deployment optimum. Sections 1–2 still analyze the original plain-PDRF rule; extending those results requires explicit additional work.

The scientific publication track evaluates mechanisms under matched assumptions. Industry utilization observations remain commercial context, rather than scientific baseline results for this model. No computational advantage over incremental DRF has been demonstrated. Heap selection can be logarithmic; full event cost also depends on allocations and feasibility checks, and the current Python timing instrumentation does not permit a fair DRF-versus-DPDRF speed claim.

The numerical report includes the regression figures directly. Utilization is separated into its post-full reference and subsequent rolling value; switching counts are plotted separately from controller CPU.

![Reserve versus post-full and rolling utilization](experiments/incremental-drf-pilot/reserve-refinement-results/reserve_refinement.png)

![Separate computation and task-change regressions](experiments/incremental-drf-pilot/reserve-refinement-results/reserve_cost_components.png)

### 4.2 Research roadmap

1. Investigate **heterogeneous session durations**, initially against the existing non-preemptive incremental-DRF policy. Hold arrival rate and mean duration fixed while introducing short/long residence populations. Examine persistent incumbent allocations, lower-end session-average service, waiting, and resource utilization. The existing exponential law already varies individual durations; it does not constitute this explicit heterogeneity experiment. Section 2's exponential-session equations do not automatically apply to other session laws.
2. Review the implemented **interruptive/reallocating DRF** pilot and its timing model before larger experiments. The agreed comparator uses the arrival insufficiency and departure-drop triggers, no reserved buffer, no history compensation, and release-all filling; events continue during allocation. The two-trace prototype establishes policy-specific repeated work and utilization costs, not general DRF inferiority. Distinguish scheduler computation from separately counted task switching, and establish a relevant physical workload scale before further claims.
3. **Reserve remains a use-case-dependent parameter; numerical exploration is paused.** Preserve the current 10% departure trigger. Present utilization and separate controller/start/stop regressions. Convert cost components into a common objective only after a deployment specifies meaningful weights; CPU process time is not interchangeable with memory/runtime switching latency. Identify use cases where stronger lower-end service warrants the tradeoff before specifying broader workload evaluation.
4. Reconcile the selected experimental extension with the analytical model and bounds. Validate tractable finite-state cases against simulation, then consolidate the manuscript around supported properties and comparisons. Trace-informed workloads remain a later stage.

The objective is comparable utilization with useful fairness and computation/disruption properties; closing the entire utilization gap is not a requirement. The earlier fresh-PDRF comparison remains diagnostic, rather than the main publication benchmark. No new numerical experiment starts before the user confirms its design and start. The heterogeneous-duration direction remains unrun; the interruptive direction now has the explicitly limited timing-aware pilot linked above.

This is the repository's sole research roadmap. Experiment reports retain their historical methods, observations, and reproduction instructions. The analytical core and historical pilots use instantaneous computation and binding. The timing-aware pilot instead advances its clock using calibrated scheduler costs, while task binding remains instantaneous; its separate assumptions are documented in its report. A manuscript draft remains the near-term deliverable, with scope determined by verified findings rather than the superseded daily schedule.
