#include <limits.h>
#include "scheduler_dpdrf.h"

static void count_full(Engine *s, bool departure) {
    if (!s->initial) {
        s->attempts++;
        if (departure) {
            s->departure_resets++;
        }
        else {
            s->arrival_resets++;
        }
    }
}

static void calculate_target(Engine *s) {
    long double totals[2] = {0.0L, 0.0L};
    long double max_weight = 0.0L;
    size_t count = 0;
    for (size_t index = 0; index < s->pooln; index++) {
        size_t id = s->active[index];
        User *u = &s->u[id];
        s->work_ids[count++] = id;
        if (u->weight > max_weight) {
            max_weight = u->weight;
        }
        for (int resource = 0; resource < 2; resource++) {
            totals[resource] += u->d[resource] / u->weight;
        }
    }
    s->work_count = count;
    s->candidate_target = 0.0L;
    if (count) {
        s->candidate_target = INFINITY;
        for (int resource = 0; resource < 2; resource++) {
            if (totals[resource] > 0.0L) {
                long double target = s->cap[resource] /
                                     totals[resource];
                if (target < s->candidate_target) {
                    s->candidate_target = target;
                }
            }
        }
    }
    long double cycles = count ?
        s->candidate_target / max_weight : 0.0L;
    s->candidate_valid = cycles >= 1.0L;
    s->candidate_has_cutoff = false;
    if (!s->candidate_valid) {
        return;
    }
    unsigned long used[2] = {0, 0};
    for (size_t index = 0; index < count; index++) {
        User *u = &s->u[s->work_ids[index]];
        u->candidate = (unsigned long)floorl(
            s->candidate_target / u->weight);
        for (int resource = 0; resource < 2; resource++) {
            used[resource] += u->candidate * u->d[resource];
        }
    }
    size_t *temporary = malloc(count * sizeof(*temporary));
    sort(s, s->work_ids, temporary, 0, count);
    free(temporary);
    for (size_t index = 0; index < count; index++) {
        User *u = &s->u[s->work_ids[index]];
        bool available = true;
        for (int resource = 0; resource < 2; resource++) {
            long double ceiling =
                (1.0L - s->reserve) * s->cap[resource];
            if ((long double)used[resource] + u->d[resource] >
                ceiling) {
                available = false;
            }
        }
        if (available) {
            s->candidate_cutoff = u->weight * u->candidate;
            s->candidate_has_cutoff = true;
            u->candidate++;
            for (int resource = 0; resource < 2; resource++) {
                used[resource] += u->d[resource];
            }
        }
    }
}

static bool apply_decreases(Engine *s) {
    for (size_t index = 0; index < s->work_count; index++) {
        size_t id = s->work_ids[index];
        User *u = &s->u[id];
        if (u->live && u->candidate < u->tasks) {
            operation_begin(s, DPDRF_APPLY);
            change(s, id, u->candidate);
            operation_end(s, DPDRF_APPLY);
            safe_boundary(s);
            if (s->now >= s->horizon || s->failed) {
                return false;
            }
        }
    }
    return true;
}

static void prepare_commitments(Engine *s) {
    s->committed[0] = s->used[0];
    s->committed[1] = s->used[1];
    for (size_t index = 0; index < s->work_count; index++) {
        User *u = &s->u[s->work_ids[index]];
        if (u->live && u->candidate > u->tasks) {
            unsigned long difference = u->candidate - u->tasks;
            for (int resource = 0; resource < 2; resource++) {
                s->committed[resource] +=
                    difference * u->d[resource];
            }
        }
    }
}

static bool apply_increases(Engine *s) {
    for (size_t index = 0; index < s->work_count; index++) {
        size_t id = s->work_ids[index];
        User *u = &s->u[id];
        if (u->live && u->candidate > u->tasks) {
            operation_begin(s, DPDRF_APPLY);
            change(s, id, u->candidate);
            operation_end(s, DPDRF_APPLY);
            safe_boundary(s);
            if (s->now >= s->horizon || s->failed) {
                return false;
            }
        }
    }
    return true;
}

static void dpdrf_start_full(Engine *s, bool departure) {
    if (s->now >= s->horizon || s->failed) return;
    bool cause = departure;
    do {
        count_full(s, cause);
        cause = false;
        s->recompute = false;
        s->filling = true;
        s->dpdrf_phase = DPDRF_CALCULATING;
        operation_begin(s, DPDRF_FULL);
        calculate_target(s);
        operation_end(s, DPDRF_FULL);
        safe_boundary(s);
        if (s->now >= s->horizon || s->failed) {
            return;
        }
        if (!s->candidate_valid) {
            s->failed = true;
            return;
        }
        if (!apply_decreases(s)) {
            return;
        }
        operation_begin(s, DPDRF_APPLY);
        prepare_commitments(s);
        operation_end(s, DPDRF_APPLY);
        s->dpdrf_phase = DPDRF_APPLYING;
        safe_boundary(s);
        if (s->now >= s->horizon || s->failed) return;
        if (!apply_increases(s)) {
            return;
        }
        s->target = s->candidate_target;
        s->cutoff = s->candidate_cutoff;
        s->has_cutoff = s->candidate_has_cutoff;
        s->reference[0] = s->used[0];
        s->reference[1] = s->used[1];
        s->committed[0] = s->used[0];
        s->committed[1] = s->used[1];
        s->dpdrf_phase = DPDRF_IDLE;
        s->filling = false;
        s->initial = false;
        s->completions++;
        full_record(s);
    } while (s->recompute && !s->failed && s->now < s->horizon);
}

static void dpdrf_arrival(Engine *s, size_t id) {
    User *u = &s->u[id];
    operation_begin(s, DPDRF_DECISION);
    set_weight(s, u);
    pool_add(s, id);
    if (s->dpdrf_phase == DPDRF_CALCULATING) {
        s->recompute = true;
        operation_end(s, DPDRF_DECISION);
        safe_boundary(s);
        return;
    }
    long double target = s->dpdrf_phase == DPDRF_APPLYING ?
                         s->candidate_target : s->target;
    long double cutoff = s->dpdrf_phase == DPDRF_APPLYING ?
                         s->candidate_cutoff : s->cutoff;
    bool has_cutoff = s->dpdrf_phase == DPDRF_APPLYING ?
                      s->candidate_has_cutoff : s->has_cutoff;
    unsigned long tasks =
        (unsigned long)floorl(target / u->weight);
    bool available = s->dpdrf_phase == DPDRF_APPLYING ?
                     fits_pending(s, u, tasks) :
                     fits(s, u, tasks);
    if (tasks && available &&
        has_cutoff &&
        u->weight * tasks <= cutoff &&
        tasks < ULONG_MAX) {
        bool extra = s->dpdrf_phase == DPDRF_APPLYING ?
                     fits_pending(s, u, tasks + 1) :
                     fits(s, u, tasks + 1);
        if (extra) {
            tasks++;
        }
    }
    if (!tasks || !available) {
        s->recompute = true;
    }
    else {
        change(s, id, tasks);
        u->candidate = tasks;
        if (s->dpdrf_phase == DPDRF_APPLYING) {
            for (int resource = 0; resource < 2; resource++) {
                s->committed[resource] +=
                    tasks * u->d[resource];
            }
        }
    }
    operation_end(s, DPDRF_DECISION);
    safe_boundary(s);
    if (s->dpdrf_phase == DPDRF_IDLE &&
        s->recompute &&
        !s->failed) {
        s->ops->start_full(s, false);
    }
}

static void dpdrf_departure(Engine *s, size_t id) {
    User *u = &s->u[id];
    if (s->dpdrf_phase == DPDRF_APPLYING) {
        for (int resource = 0; resource < 2; resource++) {
            unsigned long released =
                u->candidate * u->d[resource];
            if (released <= s->committed[resource]) {
                s->committed[resource] -= released;
            }
        }
        return;
    }
    if (!s->pooln ||
        s->filling ||
        (!s->reference[0] && !s->reference[1])) {
        return;
    }
    operation_begin(s, DPDRF_DECISION);
    bool dropped = true;
    for (int resource = 0; resource < 2; resource++) {
        if (s->reference[resource] &&
            (long double)s->used[resource] * 10.0L >=
            (long double)s->reference[resource] * 9.0L) {
            dropped = false;
        }
    }
    operation_end(s, DPDRF_DECISION);
    safe_boundary(s);
    if (dropped && !s->filling && !s->failed) {
        s->ops->start_full(s, true);
    }
}

const SchedulerOps dpdrf_scheduler = {
    .dpdrf = true,
    .start_full = dpdrf_start_full,
    .arrival = dpdrf_arrival,
    .departure = dpdrf_departure,
    .run_step = NULL
};

int main(int argc, char **argv) {
    (void)argv;
    return scheduler_main(&dpdrf_scheduler, argc);
}
