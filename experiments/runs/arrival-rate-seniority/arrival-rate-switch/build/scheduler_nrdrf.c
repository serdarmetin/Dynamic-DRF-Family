#include "scheduler_nrdrf.h"

static void nrdrf_start_full(Engine *s, bool departure) {
    if (!s->initial) {
        s->attempts++;
        if (departure) {
            s->departure_resets++;
        }
        else {
            s->arrival_resets++;
        }
    }
    operation_begin(s, DRF_RESET);
    for (size_t index = 0; index < s->pooln; index++) {
        change(s, s->active[index], 0);
    }
    s->hn = 0;
    s->work_count = 0;
    for (size_t index = 0; index < s->pooln; index++) {
        s->heap[s->hn++] = s->active[index];
    }
    heapify(s);
    s->wake = false;
    s->filling = true;
    s->resetting = true;
    operation_end(s, DRF_RESET);
    safe_boundary(s);
}

static void nrdrf_arrival(Engine *s, size_t id) {
    operation_begin(s, DRF_DECISION);
    pool_add(s, id);
    push(s, id);
    s->filling = true;
    operation_end(s, DRF_DECISION);
    safe_boundary(s);
}

static bool nrdrf_run_step(Engine *s) {
    if (s->wake) {
        operation_begin(s, DRF_DECISION);
        for (size_t index = 0; index < s->work_count; index++) {
            size_t id = s->work_ids[index];
            s->heap[s->hn++] = id;
        }
        heapify(s);
        size_t blocked_count = s->work_count;
        s->work_count = 0;
        s->wake = false;
        if (s->hn) {
            s->filling = true;
        }
        operation_end(s, DRF_DECISION);
        for (size_t index = 0; index < blocked_count; index++) {
            User *u = &s->u[s->work_ids[index]];
            if (u->blocked_for_first) {
                double end = u->live ? s->now : u->last;
                u->wait_resources += end - u->blocked_since;
                u->blocked_for_first = false;
            }
        }
        safe_boundary(s);
        return true;
    }
    if (s->hn) {
        operation_begin(s, DRF_STEP);
        size_t id = pop(s);
        User *u = &s->u[id];
        bool blocked = false;
        s->steps++;
        if (u->position != SIZE_MAX) {
            if (fits(s, u, 1)) {
                change(s, id, u->tasks + 1);
                push(s, id);
            }
            else {
                s->work_ids[s->work_count++] = id;
                blocked = isnan(u->first);
            }
        }
        operation_end(s, DRF_STEP);
        if (blocked) {
            u->blocked_since = s->now;
            u->blocked_for_first = true;
        }
        safe_boundary(s);
        return true;
    }
    if (s->filling) {
        s->filling = false;
        if (s->resetting) {
            s->reference[0] = s->used[0];
            s->reference[1] = s->used[1];
            s->resetting = false;
            s->initial = false;
            s->completions++;
            full_record(s);
        }
    }
    return false;
}

const SchedulerOps nrdrf_scheduler = {
    .dpdrf = false,
    .start_full = nrdrf_start_full,
    .arrival = nrdrf_arrival,
    .departure = NULL,
    .run_step = nrdrf_run_step
};

int main(int argc, char **argv) {
    (void)argv;
    return scheduler_main(&nrdrf_scheduler, argc);
}
