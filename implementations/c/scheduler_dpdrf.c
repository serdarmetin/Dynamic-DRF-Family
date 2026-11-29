#include "scheduler_dpdrf.h"

static void dpdrf_start_full(Engine *s, bool departure) {
    if (!s->initial) {
        s->attempts++;
        if (departure) s->departure_resets++;
        else s->arrival_resets++;
    }

    long double totals[2] = {0.0L, 0.0L};
    long double max_weight = 0.0L;
    size_t n = 0;

    for (size_t j = 0; j < s->pooln; j++) {
        size_t id = s->active[j];
        User *u = &s->u[id];
        s->work_ids[n++] = id;
        if (u->weight > max_weight) max_weight = u->weight;
        for (int r = 0; r < 2; r++) totals[r] += u->d[r] / u->weight;
    }

    s->pool_snapshot_n = n;
    s->candidate_target = 0.0L;
    if (n) {
        s->candidate_target = INFINITY;
        for (int r = 0; r < 2; r++) {
            if (totals[r] > 0.0L) {
                long double target = s->cap[r] / totals[r];
                if (target < s->candidate_target) s->candidate_target = target;
            }
        }
    }
    long double candidate_k = n ? s->candidate_target / max_weight : 0.0L;
    s->candidate_valid = candidate_k >= 1.0L;
    s->candidate_has_cutoff = false;

    if (s->candidate_valid) {
        unsigned long used[2] = {0, 0};
        for (size_t j = 0; j < n; j++) {
            User *u = &s->u[s->work_ids[j]];
            u->candidate = (unsigned long)floorl(s->candidate_target / u->weight);
            for (int r = 0; r < 2; r++) used[r] += u->candidate * u->d[r];
        }

        size_t *tmp = malloc(n * sizeof(*tmp));
        sort(s, s->work_ids, tmp, 0, n);
        free(tmp);

        for (size_t j = 0; j < n; j++) {
            User *u = &s->u[s->work_ids[j]];
            bool fits_buffer = true;
            for (int r = 0; r < 2; r++) {
                long double ceiling = (1.0L - s->reserve) * s->cap[r];
                if ((long double)used[r] + u->d[r] > ceiling) fits_buffer = false;
            }
            if (fits_buffer) {
                s->candidate_cutoff = u->weight * u->candidate;
                s->candidate_has_cutoff = true;
                u->candidate++;
                for (int r = 0; r < 2; r++) used[r] += u->d[r];
            }
        }
    }

    schedule(s, FULL, 0);
}

static void dpdrf_arrival(Engine *s, size_t id) {
    User *u = &s->u[id];
    pool_add(s, id);
    unsigned long g = (unsigned long)floorl(s->target / u->weight);
    if (!g || !fits(s, u, g)) s->ops->start_full(s, false);
    else {
        if (s->has_cutoff && u->weight * g <= s->cutoff &&
            g < ULONG_MAX && fits(s, u, g + 1)) g++;
        change(s, id, g);
    }
}

static void dpdrf_departure(Engine *s, size_t id) {
    (void)id;
    if (s->pooln && !s->filling && (s->reference[0] || s->reference[1])) {
        bool dropped = true;
        for (int r = 0; r < 2; r++) {
            if (s->reference[r] &&
                (long double)s->used[r] * 10.0L >=
                (long double)s->reference[r] * 9.0L) dropped = false;
        }
        if (dropped) s->ops->start_full(s, true);
    }
}

static void dpdrf_full_complete(Engine *s) {
    if (!s->candidate_valid) {
        s->failed = true;
        return;
    }

    for (size_t j = 0; j < s->pool_snapshot_n; j++) {
        size_t id = s->work_ids[j];
        User *u = &s->u[id];
        if (u->live && u->candidate < u->tasks) change(s, id, u->candidate);
    }
    for (size_t j = 0; j < s->pool_snapshot_n; j++) {
        size_t id = s->work_ids[j];
        User *u = &s->u[id];
        if (u->live && u->candidate >= u->tasks) change(s, id, u->candidate);
    }

    s->target = s->candidate_target;
    s->cutoff = s->candidate_cutoff;
    s->has_cutoff = s->candidate_has_cutoff;
    for (int r = 0; r < 2; r++) s->reference[r] = s->used[r];
    s->initial = false;
    s->completions++;
    full_record(s);
}

const SchedulerOps dpdrf_scheduler = {
    .dpdrf = true,
    .start_full = dpdrf_start_full,
    .arrival = dpdrf_arrival,
    .departure = dpdrf_departure,
    .dispatch_idle = NULL,
    .full_complete = dpdrf_full_complete,
    .reset_complete = NULL,
    .step_complete = NULL
};

int main(int argc, char **argv) {
    (void)argv;
    return scheduler_main(&dpdrf_scheduler, argc);
}

