#include "scheduler_internal.h"

typedef struct {
    size_t *ids;
    size_t *positions;
    size_t count;
    bool maximum;
} ShareHeap;

static ShareHeap minimum, maximum;

static int dominant_resource(Engine *s, const User *u) {
    return fraction_compare(u->d[0], s->cap[0], u->d[1], s->cap[1]) >= 0 ? 0 : 1;
}

/* Forward grant order: allocated share, decreasing task share, user ID. */
static int grant_order(Engine *s, size_t a, unsigned long a_count,
                       size_t b, unsigned long b_count) {
    const User *u = &s->u[a];
    const User *v = &s->u[b];
    int ar = dominant_resource(s, u);
    int br = dominant_resource(s, v);
    int order = fraction_compare(a_count * u->d[ar], s->cap[ar],
                                 b_count * v->d[br], s->cap[br]);
    if (order) return order;
    order = fraction_compare(v->d[br], s->cap[br], u->d[ar], s->cap[ar]);
    return order ? order : (a > b) - (a < b);
}

static bool precedes(Engine *s, ShareHeap *heap, size_t a, size_t b) {
    unsigned long a_count = s->u[a].tasks;
    unsigned long b_count = s->u[b].tasks;
    if (!heap->maximum) return grant_order(s, a, a_count, b, b_count) < 0;

    if (!a_count || !b_count) return a_count > b_count;
    return grant_order(s, a, a_count - 1, b, b_count - 1) > 0;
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
    if (!minimum.ids || !minimum.positions || !maximum.ids || !maximum.positions) {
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

static size_t find_donor(Engine *s, size_t recipient_id) {
    User *recipient = &s->u[recipient_id];
    size_t donor_id = maximum.ids[0];
    User *donor = &s->u[donor_id];
    if (donor_id == recipient_id || !donor->tasks ||
        recipient->d[0] > s->cap[0] || recipient->d[1] > s->cap[1]) {
        return SIZE_MAX;
    }

    /* An exact reclaim can only undo a later grant. */
    return grant_order(s, donor_id, donor->tasks - 1,
                       recipient_id, recipient->tasks) > 0 ? donor_id : SIZE_MAX;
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
    free(minimum.positions);
    free(maximum.ids);
    free(maximum.positions);
    return result;
}
