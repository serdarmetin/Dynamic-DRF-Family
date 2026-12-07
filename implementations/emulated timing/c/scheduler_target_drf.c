#include "scheduler_internal.h"
#include <float.h>

typedef struct {
    size_t *ids;
    size_t *positions;
    size_t count;
    bool maximum;
} ShareHeap;

static ShareHeap minimum, maximum;
static long double *catchup_target;

static long double task_share(Engine *s, User *user);
static unsigned long searches, examined, found;

static int share_order(Engine *s, size_t a, unsigned long a_tasks,
                       size_t b, unsigned long b_tasks) {
    const User *u = &s->u[a];
    const User *v = &s->u[b];
    int ar = fraction_compare(u->d[0], s->cap[0], u->d[1], s->cap[1]) >= 0 ? 0 : 1;
    int br = fraction_compare(v->d[0], s->cap[0], v->d[1], s->cap[1]) >= 0 ? 0 : 1;
    int order = fraction_compare(a_tasks * u->d[ar], s->cap[ar],
                                 b_tasks * v->d[br], s->cap[br]);
    if (!order) {
        order = fraction_compare(v->d[br], s->cap[br], u->d[ar], s->cap[ar]);
    }
    return order ? order : (a > b) - (a < b);
}

static int ranked_share_order(Engine *s, size_t a, size_t b) {
    return share_order(s, a, s->u[a].tasks, b, s->u[b].tasks);
}

static bool precedes(Engine *s, ShareHeap *heap, size_t a, size_t b) {
    int order = ranked_share_order(s, a, b);
    return heap->maximum ? order > 0 : order < 0;
}

static void place(ShareHeap *heap, size_t position, size_t id) {
    heap->ids[position] = id;
    heap->positions[id] = position;
}

static void repair(Engine *s, ShareHeap *heap, size_t position) {
    size_t id = heap->ids[position];
    if (position && precedes(s, heap, id, heap->ids[(position - 1) / 2])) {
        while (position) {
            size_t parent = (position - 1) / 2;
            if (!precedes(s, heap, id, heap->ids[parent])) break;
            place(heap, position, heap->ids[parent]);
            position = parent;
        }
    } else {
        while (position * 2 + 1 < heap->count) {
            size_t child = position * 2 + 1;
            if (child + 1 < heap->count &&
                precedes(s, heap, heap->ids[child + 1], heap->ids[child])) {
                child++;
            }
            if (!precedes(s, heap, heap->ids[child], id)) break;
            place(heap, position, heap->ids[child]);
            position = child;
        }
    }
    place(heap, position, id);
}

static void insert(Engine *s, ShareHeap *heap, size_t id) {
    size_t position = heap->count++;
    place(heap, position, id);
    repair(s, heap, position);
}

static void remove_user(Engine *s, ShareHeap *heap, size_t id) {
    size_t position = heap->positions[id];
    size_t last = --heap->count;
    if (position != last) {
        place(heap, position, heap->ids[last]);
        repair(s, heap, position);
    }
}

static void initialise(Engine *s, bool departure) {
    (void)departure;
    size_t capacity = s->n ? s->n : 1;
    minimum = (ShareHeap){s->heap,
                          calloc(capacity, sizeof(size_t)), 0, false};
    maximum = (ShareHeap){calloc(capacity, sizeof(size_t)),
                          calloc(capacity, sizeof(size_t)), 0, true};
    catchup_target = calloc(capacity, sizeof(*catchup_target));
    if (!minimum.ids || !minimum.positions || !maximum.ids || !maximum.positions || !catchup_target) {
        fputs("Unable to allocate balancing heaps\n", stderr);
        exit(EXIT_FAILURE);
    }
    operation_begin(s, DRF_RESET);
    for (size_t i = 0; i < s->pooln; i++) {
        insert(s, &minimum, s->active[i]);
        insert(s, &maximum, s->active[i]);
    }
    operation_end(s, DRF_RESET);
}

static void arrival(Engine *s, size_t id) {
    operation_begin(s, DRF_DECISION);
    if (minimum.count) {
        size_t head = minimum.ids[0];
        User *incumbent = &s->u[head];
        catchup_target[id] = catchup_target[head] > 0
            ? catchup_target[head]
            : incumbent->tasks * task_share(s, incumbent);
    }
    pool_add(s, id);
    insert(s, &minimum, id);
    insert(s, &maximum, id);
    operation_end(s, DRF_DECISION);
}

static void departure(Engine *s, size_t id) {
    operation_begin(s, DRF_DECISION);
    remove_user(s, &minimum, id);
    remove_user(s, &maximum, id);
    operation_end(s, DRF_DECISION);
}

static long double task_share(Engine *s, User *user) {
    return fmaxl((long double)user->d[0] / s->cap[0],
                 (long double)user->d[1] / s->cap[1]);
}

static size_t find_donor(Engine *s, size_t recipient_id) {
    User *recipient = &s->u[recipient_id];
    size_t highest = maximum.ids[0];
    if (highest == recipient_id || !s->u[highest].tasks ||
        recipient->d[0] > s->cap[0] || recipient->d[1] > s->cap[1]) {
        return SIZE_MAX;
    }
    if (s->initial || catchup_target[recipient_id] == 0) return SIZE_MAX;

    searches++;
    size_t selected = SIZE_MAX;
    User *head = &s->u[highest];
    examined++;
    if (share_order(s, highest, head->tasks - 1, recipient_id, recipient->tasks) > 0) {
        found++;
        return highest;
    }
    for (size_t k = 1; k < maximum.count; k++) {
        size_t id = maximum.ids[k];
        User *donor = &s->u[id];
        examined++;
        if (id != recipient_id && donor->tasks &&
            share_order(s, id, donor->tasks - 1, recipient_id, recipient->tasks) > 0 &&
            (selected == SIZE_MAX || ranked_share_order(s, id, selected) > 0)) {
            selected = id;
        }
    }
    found += selected != SIZE_MAX;
    return selected;
}

static bool step(Engine *s) {
    if (!minimum.count) return false;

    operation_begin(s, DRF_STEP);
    size_t recipient_id = minimum.ids[0];
    User *recipient = &s->u[recipient_id];
    size_t changed = SIZE_MAX;
    if (fits(s, recipient, 1)) {
        changed = recipient_id;
        change(s, changed, recipient->tasks + 1);
        if (catchup_target[recipient_id] > 0 &&
            recipient->tasks * task_share(s, recipient) + LDBL_EPSILON >= catchup_target[recipient_id]) {
            catchup_target[recipient_id] = 0;
        }
    } else {
        changed = find_donor(s, recipient_id);
        if (changed != SIZE_MAX) {
            change(s, changed, s->u[changed].tasks - 1);
        }
    }
    s->steps++;
    if (changed != SIZE_MAX) {
        /* The tentative count is visible until operation_end commits it. */
        repair(s, &minimum, minimum.positions[changed]);
        repair(s, &maximum, maximum.positions[changed]);
    }
    operation_end(s, DRF_STEP);
    if (changed != SIZE_MAX) return true;
    if (s->initial) {
        s->initial = false;
        s->completions++;
        full_record(s);
    }
    return false;
}

static const SchedulerOps balanced_drf = {
    .dpdrf = false,
    .start_full = initialise,
    .arrival = arrival,
    .departure = departure,
    .run_step = step
};

int main(int argc, char **argv) {
    (void)argv;
    int result = scheduler_main(&balanced_drf, argc);
    free(catchup_target);
    free(minimum.positions);
    free(maximum.ids);
    free(maximum.positions);
    printf("{\"type\":\"donor_search\",\"searches\":%lu,\"examined\":%lu,\"found\":%lu}\n", searches, examined, found);
    return result;
}
