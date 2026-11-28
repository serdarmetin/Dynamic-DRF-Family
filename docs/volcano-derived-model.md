# Volcano allocation model derived from v1.13.0

**Source-audit background.** The intended comparison policies and pending implementation correction are defined in the [model](../DPDRF-model.md#6-drf-comparison-policies); the experiments do not reproduce the complete Volcano scheduler.

Source audit: 24 November 2026. Release commit: `943b8c23d402462b63f1e21f7f7a39129ba8d63c`.

This document specifies a released scheduler path before adapting it to the DPDRF evaluation. It reports source inspection, not execution of Volcano or empirical equivalence testing. The configuration below is the built-in fallback configuration in the source; installations can override it.

## 1. Configuration that defines the mechanism

The built-in configuration in `pkg/scheduler/util.go`, lines 39–52, is:

```yaml
actions: "enqueue, allocate, backfill"
tiers:
- plugins:
  - name: priority
  - name: gang
  - name: conformance
- plugins:
  - name: overcommit
  - name: drf
  - name: predicates
  - name: proportion
  - name: nodeorder
```

There is no `preempt` or `reclaim` action in this configuration. The DRF plugin registers a preemption callback, but that does not execute a preemption action. An optional preemptive configuration is a different mechanism and must be specified separately.

## 2. Native state and units

- A Volcano job is a group of submitted tasks (pods), associated with a PodGroup and an administrative queue. A scheduler session is one scheduling pass; it is not a DPDRF user's residence period.
- Nodes have resource capacity vectors. For resource r, let R_r be the sum of the allocatable capacities included in the scheduling snapshot.
- Task j of job i has resource request d_ijr. Requests can differ within a native Volcano job.
- Let A_ir be the sum of requests of tasks of job i in allocated statuses. At session opening the DRF plugin reconstructs this quantity from the snapshot. During the session its allocation/deallocation callbacks update it.
- The job share is q_i = max_r(A_ir / R_r). It is based on assigned resource requests, not measured physical consumption.
- A job also has a priority, creation time, unique ID, minimum member count, optional minimum resource vector, and a finite set of pending tasks. A job's requested replica count is an input to Volcano.
- Node resource checks distinguish currently idle resources from resources expected to become idle (for example, after an eviction). Allocations against currently idle capacity are bound; allocations against future idle capacity can be pipelined. Binding and actual execution are asynchronous.

Sources: `plugins/drf/drf.go`, `api/job_info.go`, `actions/allocate/allocate.go`, `framework/statement.go`.

## 3. Timing and state refresh

`scheduler.go` opens a session using the current cache snapshot, executes the configured actions in order, and closes it. `options.go` sets the default scheduling period to one second. The loop uses `wait.Until`: the configured period is a delay between executions, not a guarantee of fixed wall-clock start times independent of scheduling cost. Cache visibility and binding add implementation delays.

Arrivals, task completions, deletions and node changes affect later snapshots; they do not each invoke a global DRF reallocation. Removing a job at a DPDRF user's departure is a workload convention for the proposed comparison, not a native stochastic departure model supplied by Volcano.

## 4. Admission: enqueue is distinct from receiving resources

The enqueue action processes pending PodGroups. When the minimum resource vector is absent, its explicit shortcut admits the group to the Inqueue state. Otherwise it calls the enabled admission callbacks. A positive admission decision means eligible for allocation, not guaranteed execution.

The default plugins include two material admission checks. Define U_r as currently used resources, I^o_r as the overcommit plugin's inqueue reservation accounting, I^p_r as the proportion plugin's inqueue accounting, and E_r as its elastic allocation accounting. These are plugin snapshot quantities, not additional physical resources. For a candidate job with minimum resource vector b_i:

- Overcommit checks I^o_r + b_ir <= 1.2 R_r - U_r on the requested dimensions. The factor 1.2 is the default admission allowance; actual node allocation still checks physical capacity.
- Proportion checks b_ir + U^q_r + I^p_r - E^q_r <= C^q_r on the requested dimensions, where U^q is current allocation of its queue and C^q is the queue's effective capability. With one queue and no restrictive capability/guarantee configuration, this capability is R.

Do not identify the two inqueue quantities without verifying job states. The code includes full minimum reservations for Inqueue jobs, and remaining positive minimum-resource deficits for qualifying Running jobs. The proportion plugin additionally computes elastic allocations as the positive part of allocation minus a job's minimum vector. Successful enqueues update reservation accounting before subsequent candidates are considered.

Sources: `actions/enqueue/enqueue.go`, `plugins/overcommit/overcommit.go`, `plugins/proportion/proportion.go`, `plugins/util/util.go`, `api/job_info.go`.

## 5. Ordering jobs

The framework consults configured ordering callbacks in tier and plugin order. The first nonzero result decides. Under the built-in configuration, the job comparison is:

1. Higher job priority first (`priority`).
2. A job not yet satisfying its minimum member criterion before a ready job (`gang`).
3. Smaller current dominant share q_i first (`drf`).
4. Earlier creation timestamp, then lexicographically smaller unique ID (framework fallback).

Thus the default is not globally pure dominant-share ordering when job priorities or minimum-readiness states differ. For equal priorities and minimum member count one, a job with no allocated tasks is unready and has q_i = 0; once it receives its first task it is ready. For positive demands, these readiness rules agree with placing zero-allocation users before positive-allocation users.

Administrative queues are selected first, using configured queue-order callbacks. Jobs are selected within a queue. A single open queue removes competition between administrative queues but does not remove pending work.

Sources: `framework/session_plugins.go` lines 552–575; `plugins/priority/priority.go` lines 71–89; `plugins/gang/gang.go` lines 117–149; `plugins/drf/drf.go` lines 326–344.

## 6. Allocation within a scheduling pass

The allocate action constructs priority queues of eligible jobs and pending tasks. It excludes scheduling-gated tasks and empty resource requests from this action. For a selected job:

1. Select a pending task according to the task-order callbacks and fallback.
2. Check administrative queue eligibility/capacity and node predicates.
3. Select a suitable node using the node scoring callbacks.
4. Reserve the task's resources in the session and invoke allocation callbacks, immediately updating its job's dominant share.
5. Once the job satisfies its minimum readiness criterion, return control to inter-job selection after this successful assignment if there are further pending tasks.
6. Reinsert a job with remaining pending tasks into the job priority queue, so its updated share affects the next choice.

If minimum readiness requires several tasks, a selected job can receive several tentative assignments before returning to inter-job selection. A partial assignment that cannot satisfy readiness can be rolled back. This behaviour must not be replaced by unconditional one-task interleaving for general gang jobs.

An infeasible task does not stop the entire scheduling pass. Depending on readiness, remaining roles and cached fit failures, the action either skips tasks or stops its current job attempt, then can process other jobs. Pending tasks that were unsuccessfully attempted remain unallocated in the job state and can be reconsidered in later passes; removal from a pass-local priority queue is not job cancellation.

The default backfill action selects BestEffort tasks. It is not a general additional fill pass for our positive CPU/memory-request tasks.

Sources: `actions/allocate/allocate.go` lines 85–214 and 356–450; `api/job_info.go` lines 854–890; `framework/statement.go`; `actions/backfill/backfill.go` lines 114–163.

## 7. Specialization to the existing DPDRF resource setting

The following are explicit workload/domain restrictions, not changes to Volcano's DRF formula:

- One user is represented by one job, with one task role and identical positive CPU/memory request vector d_i for its tasks.
- All jobs have equal priority and minimum member count one. No per-role minimum greater than one, scheduling gates, topology constraints, system-critical jobs or additional placement restrictions are introduced.
- Use one open administrative queue with capacity available to the workload.
- Represent the pooled capacity by a single allocatable node if the experiment intends to exclude fragmentation. Summing capacity across multiple nodes while ignoring per-node fit would not reproduce native placement.
- Maintain enough submitted pending tasks that an explicit replica count never limits feasible allocation. A finite sufficient supply is M_i = floor(min over r with d_ir > 0 of R_r/d_ir) + 1. This is a representation of saturated demand, not a maximum demand imposed on the DPDRF user. It can affect implementation overhead and must be reported in runtime comparisons.
- Use the same external user arrival/departure trace as DPDRF. Departures remove all tasks of that job. Workers persist throughout the user's residence unless a tested policy removes them. This persistence is an evaluation workload assumption.
- For policy-only comparisons, successful bindings may be idealized as immediate, consistently with DPDRF. Such results do not measure real Kubernetes startup, deletion or cache delay.

Retain native admission gates, or prove that they do not bind on the evaluated traces. Removing them without explanation would change the configured mechanism. Use b_i = d_i when representing a one-task minimum resource requirement, subject to the controller-generated PodGroup fields actually used in an implementation test.

For jobs that have passed admission in this specialization, the allocation kernel reduces to:

1. Set residual L_r = R_r - sum_i g_i d_ir, retaining incumbent g_i.
2. Order candidate users by q_i = g_i ds_i, where ds_i = max_r d_ir/R_r, breaking equal shares by creation time and unique ID.
3. For the selected user, if d_ir <= L_r for every r, assign one task: g_i <- g_i + 1 and L_r <- L_r - d_ir, then reinsert the user with its updated share.
4. If the selected user's identical tasks cannot fit, skip its remaining identical tasks for the purpose of the mathematical allocation result and consider other users. The native implementation can still spend time checking/skipping queued tasks; this mathematical shortcut does not establish CPU equivalence.
5. End the allocation pass when every remaining candidate is infeasible or has no pending task.

Because residual resources only decrease during the default allocate action, an identical task that fails resource fit cannot become feasible later in that same action. This justifies the mathematical skip, under these restrictions. It does not apply unchanged to heterogeneous tasks within a job or configurations with resource-releasing actions.

Between passes, allocations change through the external trace and successful binding/release processing. A newly arrived user with zero tasks waits if no assignment fits; admission alone does not grant service. An incumbent's allocation never decreases in this default policy except through task completion/deletion or external departure.

## 8. What has and has not been established

Established from the source: built-in configuration, scheduling-loop structure, dominant-share calculation, priority and readiness precedence, creation-time/UID tie breaking, incremental share updates, native admission checks, preservation of incumbents without eviction actions, and pass-local treatment of failed assignments.

Derived under explicit restrictions: the pooled, equal-priority, identical-task allocation kernel above. This is a code-grounded specialization of a released mechanism, not a newly attributed Volcano theorem.

Not established: trace equivalence against running Volcano, actual computation/runtime costs, physical service latency, or suitability/superiority of any experimental policy. No experiments have been run for this model.

An optional preemption study must trace the preempt action and all configured victim-selection callbacks. In particular, the priority plugin's inter-job victim filter rejects equal/higher-priority jobs, and plugin tiers affect which callbacks jointly decide. Adding a `preempt` action is not synonymous with instantaneous global DRF rebalancing.

## Source links

All links use the immutable release commit.

- [Built-in configuration](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/util.go#L39-L52)
- [Scheduling loop](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/scheduler.go#L87-L132)
- [Scheduling period](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/cmd/scheduler/app/options/options.go#L32-L35)
- [DRF initialization, ordering and callbacks](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/drf/drf.go)
- [Allocate action](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/actions/allocate/allocate.go)
- [Framework callback precedence](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/framework/session_plugins.go)
- [Gang readiness and ordering](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/gang/gang.go)
- [Priority ordering and victim filtering](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/priority/priority.go)
- [Enqueue action](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/actions/enqueue/enqueue.go)
- [Admission overcommit](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/overcommit/overcommit.go)
- [Queue capabilities, reservations and allocations](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/proportion/proportion.go)
- [Reservation accounting helper](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/plugins/util/util.go)
- [Task readiness, role feasibility and elastic resources](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/api/job_info.go)
- [Allocation and binding transactions](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/framework/statement.go)
- [BestEffort backfill](https://github.com/volcano-sh/volcano/blob/943b8c23d402462b63f1e21f7f7a39129ba8d63c/pkg/scheduler/actions/backfill/backfill.go)
