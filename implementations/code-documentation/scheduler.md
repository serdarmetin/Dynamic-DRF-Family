# Scheduler function guide

This document describes the functions in `implementations/simulated timing/c/scheduler.c`. That file handles the common simulation, accounting and output; algorithm-specific decisions are supplied by the policy callbacks.

## Functions

### `static void touch(User *u, double t)`

Accumulates the user's task-service integral and, while the user has no tasks, zero-service duration from `u->last` to `t`. Then it advances `u->last`.

### `static void advance(Engine *s, double t)`

Advances the simulation clock to `t`. It accumulates normalized resource-use area and controller busy time over the elapsed interval, then updates `s->now`.

### `bool fits(Engine *s, User *u, unsigned long count)`

Returns whether assigning `count` tasks to `u` would fit within the remaining capacity of both resources.

### `void change(Engine *s, size_t id, unsigned long count)`

Changes user `id`'s allocation to `count`. It updates service integrals, task-start and task-stop counters, resource totals, and the user's first-service time.

### `static int fraction_compare(unsigned long an, unsigned long ad, unsigned long bn, unsigned long bd)`

Compares the non-negative fractions `an/ad` and `bn/bd` using repeated quotient and remainder steps, avoiding cross multiplication.

### `int compare(Engine *s, size_t a, size_t b, bool candidate)`

Compares users by allocated dominant share, using either their current task counts or DPDRF candidate counts according to `candidate`. It compares shares exactly and breaks ties by user ID.

### `void push(Engine *s, size_t id)`

Inserts a user ID into the minimum heap and moves it upward until the heap ordering is restored.

### `size_t pop(Engine *s)`

Removes and returns the minimum user ID from the heap, then restores the heap ordering.

### `void heapify(Engine *s)`

Rebuilds the minimum heap from its current entries using bottom-up heap construction.

### `void full_record(Engine *s)`

Prints a JSON record for a completed full allocation, including time, resource use, accumulated utilisation area and residual capacity percentages.

### `void sort(Engine *s, size_t *v, size_t *tmp, size_t lo, size_t hi)`

Stable merge-sorts the user IDs in `v[lo:hi]` by their DPDRF candidate dominant shares, using `tmp` as the temporary merge array.

### `static double cost(Engine *s, int key)`

Returns the action cost for `key` at the current active population. It scales below the first calibration knot, scales above the last, and linearly interpolates between knots.

### `void schedule(Engine *s, Action action, int key)`

Marks `action` as pending and sets its completion time to the current time plus the corresponding interpolated cost.

### `void set_weight(Engine *s, User *u)`

Computes and stores the user's dominant share, `max(d[0]/cap[0], d[1]/cap[1])`.

### `void pool_add(Engine *s, size_t id)`

Adds a user ID to the dense active-user array and records the user's array position.

### `void pool_remove(Engine *s, size_t id)`

Removes a user from the active-user array by swapping in its last entry, updating that user's position, and marking the removed user's position as absent.

### `static void dispatch(Engine *s)`

If the scheduler is idle and has pending external events, starts dispatching the next one with the policy-specific dispatch cost. If no external event is pending, it calls the policy's idle-dispatch callback when present.

### `static void external(Engine *s)`

Applies the next arrival or departure at its supplied time. Arrivals become live and receive a dominant-share weight; departures release their resources and leave the active pool. It advances the trace index and updates the peak pending-event count.

### `static void complete(Engine *s)`

Advances time to the pending action's completion, clears that action, and calls the corresponding policy callback. A dispatched arrival is passed to the policy only if the user is still live; departures are passed to the policy's departure callback when one exists.

### `static void snapshot(Engine *s, const char *type)`

When verbose state output is enabled, prints the current time, used resources and live users' task counts. The experiment controller does not enable this output; the correctness checker uses it for state-by-state comparisons.

### `static void read_input(Engine *s)`

Reads the fixed-order workload from standard input, allocates arrays for users, events and policy workspaces, loads initial demands and the event trace, and initializes the active pool and simulation state. It assumes the supplied input is valid.

### `static void finish(Engine *s)`

Prints the run summary and one service record per user. Live users are observed through the final simulation time before their metrics are calculated.

### `static void cleanup(Engine *s)`

Frees the arrays allocated for users, heap, work IDs, active users, events and calibration costs.

### `int scheduler_main(const SchedulerOps *ops, int argc)`

Initializes the shared engine, reads the workload, and asks the selected policy to start its initial allocation. It repeatedly processes the next external event or controller completion until the horizon or a failed allocation, then prints results and frees allocated memory. Each algorithm's `main` calls this function with its own policy callbacks.
