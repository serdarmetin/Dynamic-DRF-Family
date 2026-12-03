#define _GNU_SOURCE
#include <limits.h>
#include <string.h>
#include "scheduler_internal.h"

static const char *operation_name[OPERATION_COUNT] = {
    "dpdrf_full",
    "drf_step",
    "drf_reset",
    "dpdrf_decision",
    "drf_decision",
    "dpdrf_apply"
};

static double seconds_between(struct timespec start, struct timespec end) {
    return (double)(end.tv_sec - start.tv_sec) +
           (double)(end.tv_nsec - start.tv_nsec) / 1000000000.0;
}

static void touch(User *u, double time) {
    double duration = time - u->last;
    u->integral += duration * (double)u->tasks;
    if (!u->tasks) {
        u->zero += duration;
    }
    u->last = time;
}

static void record_checkpoints(Engine *s, double time) {
    static const double times[] = {8, 10, 10.25, 10.5, 11, 12, 13};
    static size_t next = 0;
    if (next == sizeof(times) / sizeof(*times) || time < times[next]) return;
    unsigned long *counts = calloc(s->n, sizeof(*counts));
    if (!counts) exit(EXIT_FAILURE);
    for (size_t id = 0; id < s->n; id++) counts[id] = s->u[id].tasks;
    for (size_t i = 0; i < s->change_count; i++) {
        counts[s->changes[i].id] = s->changes[i].previous;
    }
    while (next < sizeof(times) / sizeof(*times) && time >= times[next]) {
        printf("{\"type\":\"checkpoint\",\"time\":%.17g,\"counts\":[", times[next++]);
        bool comma = false;
        for (size_t id = 0; id < s->n; id++) {
            if (!s->u[id].live) continue;
            printf("%s[%zu,%lu]", comma ? "," : "", id, counts[id]);
            comma = true;
        }
        puts("]}");
    }
    free(counts);
}

static void advance(Engine *s, double time) {
    record_checkpoints(s, time);
    double duration = time - s->now;
    double after_10 = fmax(0, time - fmax(10, s->now));
    for (int resource = 0; resource < 2; resource++) {
        double used_fraction = (double)s->used[resource] / s->cap[resource];
        s->area[resource] += duration * used_fraction;
        s->area_after_10[resource] += after_10 * used_fraction;
    }
    s->now = time;
}

bool fits(Engine *s, User *u, unsigned long count) {
    for (int resource = 0; resource < 2; resource++) {
        if (u->d[resource] &&
            count > (s->cap[resource] - s->used[resource]) / u->d[resource]) {
            return false;
        }
    }
    return true;
}

bool fits_pending(Engine *s, User *u, unsigned long count) {
    for (int resource = 0; resource < 2; resource++) {
        if (s->committed[resource] > s->cap[resource]) {
            return false;
        }
        unsigned long free = s->cap[resource] - s->committed[resource];
        if (u->d[resource] && count > free / u->d[resource]) {
            return false;
        }
    }
    return true;
}

void change(Engine *s, size_t id, unsigned long count) {
    User *u = &s->u[id];
    if (u->tasks == count) return;
    s->changes[s->change_count++] = (AllocationChange){id, u->tasks};
    u->tasks = count;
}

static void commit_change(Engine *s, User *u, unsigned long count) {
    touch(u, s->now);
    if (count > u->tasks) {
        unsigned long difference = count - u->tasks;
        if (s->initial) {
            s->initial_starts += difference;
        }
        else {
            s->starts += difference;
        }
        for (int resource = 0; resource < 2; resource++) {
            s->used[resource] += difference * u->d[resource];
        }
    }
    else {
        unsigned long difference = u->tasks - count;
        s->stops += difference;
        for (int resource = 0; resource < 2; resource++) {
            s->used[resource] -= difference * u->d[resource];
        }
    }
    u->tasks = count;
    if (count && isnan(u->first)) {
        u->first = s->now;
    }
}

static int fraction_compare(unsigned long an, unsigned long ad,
                            unsigned long bn, unsigned long bd) {
    int direction = 1;
    for (;;) {
        unsigned long aq = an / ad;
        unsigned long bq = bn / bd;
        if (aq != bq) {
            return direction * ((aq > bq) - (aq < bq));
        }
        unsigned long ar = an % ad;
        unsigned long br = bn % bd;
        if (!ar || !br) {
            return direction * ((ar > 0) - (br > 0));
        }
        an = ad;
        ad = ar;
        bn = bd;
        bd = br;
        direction = -direction;
    }
}

int compare(Engine *s, size_t a, size_t b, bool candidate) {
    User *x = &s->u[a];
    User *y = &s->u[b];
    int xr = fraction_compare(x->d[0], s->cap[0],
                              x->d[1], s->cap[1]) >= 0 ? 0 : 1;
    int yr = fraction_compare(y->d[0], s->cap[0],
                              y->d[1], s->cap[1]) >= 0 ? 0 : 1;
    unsigned long xt = candidate ? x->candidate : x->tasks;
    unsigned long yt = candidate ? y->candidate : y->tasks;
    int result = fraction_compare(xt * x->d[xr], s->cap[xr],
                                  yt * y->d[yr], s->cap[yr]);
    if (result) {
        return result;
    }
    return (a > b) - (a < b);
}

void push(Engine *s, size_t id) {
    size_t position = s->hn++;
    while (position) {
        size_t parent = (position - 1) / 2;
        if (compare(s, s->heap[parent], id, false) <= 0) {
            break;
        }
        s->heap[position] = s->heap[parent];
        position = parent;
    }
    s->heap[position] = id;
}

size_t pop(Engine *s) {
    size_t result = s->heap[0];
    size_t id = s->heap[--s->hn];
    size_t position = 0;
    while (2 * position + 1 < s->hn) {
        size_t child = 2 * position + 1;
        if (child + 1 < s->hn &&
            compare(s, s->heap[child + 1], s->heap[child], false) < 0) {
            child++;
        }
        if (compare(s, id, s->heap[child], false) <= 0) {
            break;
        }
        s->heap[position] = s->heap[child];
        position = child;
    }
    if (s->hn) {
        s->heap[position] = id;
    }
    return result;
}

void heapify(Engine *s) {
    for (size_t start = s->hn / 2; start > 0; start--) {
        size_t position = start - 1;
        size_t id = s->heap[position];
        while (2 * position + 1 < s->hn) {
            size_t child = 2 * position + 1;
            if (child + 1 < s->hn &&
                compare(s, s->heap[child + 1], s->heap[child], false) < 0) {
                child++;
            }
            if (compare(s, id, s->heap[child], false) <= 0) {
                break;
            }
            s->heap[position] = s->heap[child];
            position = child;
        }
        s->heap[position] = id;
    }
}

void sort(Engine *s, size_t *values, size_t *temporary,
          size_t low, size_t high) {
    if (high - low < 2) {
        return;
    }
    size_t middle = low + (high - low) / 2;
    sort(s, values, temporary, low, middle);
    sort(s, values, temporary, middle, high);
    size_t left = low;
    size_t right = middle;
    size_t output = low;
    while (left < middle || right < high) {
        if (right == high ||
            (left < middle &&
             compare(s, values[left], values[right], true) <= 0)) {
            temporary[output++] = values[left++];
        }
        else {
            temporary[output++] = values[right++];
        }
    }
    memcpy(values + low, temporary + low,
           (high - low) * sizeof(*values));
}

void set_weight(Engine *s, User *u) {
    long double first = (long double)u->d[0] / (long double)s->cap[0];
    long double second = (long double)u->d[1] / (long double)s->cap[1];
    u->weight = fmaxl(first, second);
}

void pool_add(Engine *s, size_t id) {
    User *u = &s->u[id];
    u->position = s->pooln;
    s->active[s->pooln++] = id;
}

void pool_remove(Engine *s, size_t id) {
    User *u = &s->u[id];
    if (u->position == SIZE_MAX) {
        return;
    }
    size_t moved = s->active[--s->pooln];
    s->active[u->position] = moved;
    s->u[moved].position = u->position;
    u->position = SIZE_MAX;
}

void full_record(Engine *s) {
    printf("{\"type\":\"full_completed\",\"time\":%.17g,"
           "\"used\":[%lu,%lu],\"area\":[%.17g,%.17g],"
           "\"residual_percent\":[%.17g,%.17g]}\n",
           s->now,
           s->used[0],
           s->used[1],
           s->area[0],
           s->area[1],
           100.0 * (1.0 - (double)s->used[0] / s->cap[0]),
           100.0 * (1.0 - (double)s->used[1] / s->cap[1]));
}

void operation_begin(Engine *s, Operation operation) {
    (void)operation;
    clock_gettime(CLOCK_MONOTONIC, &s->operation_started);
}

static double elapsed_operation(const Engine *s) {
    struct timespec finished;
    clock_gettime(CLOCK_MONOTONIC, &finished);
    return seconds_between(s->operation_started, finished);
}

enum { CLOCK_SAMPLES = 200000, CLOCK_WARMUP = 1000, CLOCK_TRIM = CLOCK_SAMPLES / 100 };

static int compare_durations(const void *left, const void *right) {
    double a = *(const double *)left;
    double b = *(const double *)right;
    return (a > b) - (a < b);
}

static void calibrate_clock(Engine *s) {
    double *samples = malloc(CLOCK_SAMPLES * sizeof(*samples));
    if (!samples) {
        fputs("Unable to allocate clock calibration samples\n", stderr);
        exit(EXIT_FAILURE);
    }

    for (int i = -CLOCK_WARMUP; i < CLOCK_SAMPLES; i++) {
        operation_begin(s, DRF_STEP);
        double elapsed = elapsed_operation(s);
        if (i >= 0) samples[i] = elapsed;
    }

    qsort(samples, CLOCK_SAMPLES, sizeof(*samples), compare_durations);
    double total = 0;
    for (int i = CLOCK_TRIM; i < CLOCK_SAMPLES - CLOCK_TRIM; i++) {
        total += samples[i];
    }
    s->clock_baseline_seconds = total / (CLOCK_SAMPLES - 2 * CLOCK_TRIM);
    free(samples);
}

void operation_end(Engine *s, Operation operation) {
    double raw_duration = elapsed_operation(s);
    double duration = fmax(0, raw_duration - s->clock_baseline_seconds);
    s->raw_operation_seconds[operation] += raw_duration;
    if (raw_duration <= s->clock_baseline_seconds) {
        s->clock_zeroed_count[operation]++;
    }
    s->operation_seconds[operation] += duration;
    s->operation_count[operation]++;
    double observed = (s->horizon - s->now) * s->seconds_per_unit;
    if (observed > duration) {
        observed = duration;
    }
    if (observed > 0.0) {
        s->busy_observed_seconds += observed;
    }
    double completion = s->now + duration / s->seconds_per_unit;
    double end = fmin(s->horizon, completion);
    s->busy_after_10_seconds += fmax(0, end - fmax(10, s->now)) * s->seconds_per_unit;
    advance(s, end);
    for (size_t i = 0; i < s->change_count; i++) {
        AllocationChange change = s->changes[i];
        User *u = &s->u[change.id];
        unsigned long count = u->tasks;
        u->tasks = change.previous;
        if (completion <= s->horizon) commit_change(s, u, count);
    }
    s->change_count = 0;
}

static const Event *external(Engine *s) {
    Event *event = &s->events[s->index++];
    User *u = &s->u[event->id];
    double delay = s->now - event->time;
    if (delay > 0.0) {
        s->event_delay_total += delay;
        if (delay > s->event_delay_max) {
            s->event_delay_max = delay;
        }
    }
    if (event->kind == 'A') {
        u->live = true;
        u->arrival = event->time;
        u->wait_busy = s->now - event->time;
        u->last = event->time;
    }
    else {
        touch(u, s->now);
        u->live = false;
        for (int resource = 0; resource < 2; resource++) {
            s->used[resource] -= u->tasks * u->d[resource];
        }
        s->departure_stops += u->tasks;
        pool_remove(s, event->id);
        s->wake = true;
    }
    return event;
}

void safe_boundary(Engine *s) {
    while (!s->failed && s->now < s->horizon && s->index < s->ne &&
           s->events[s->index].time <= s->now) {
        const Event *event = external(s);
        if (event->kind == 'A' && s->ops->arrival) {
            s->ops->arrival(s, event->id);
        }
        else if (event->kind == 'D' && s->ops->departure) {
            s->ops->departure(s, event->id);
        }
    }
}

static void snapshot(Engine *s, const char *type) {
    if (!s->verbose) {
        return;
    }
    printf("{\"type\":\"%s\",\"time\":%.17g,"
           "\"used\":[%lu,%lu],\"counts\":[",
           type, s->now, s->used[0], s->used[1]);
    bool comma = false;
    for (size_t id = 0; id < s->n; id++) {
        if (s->u[id].live) {
            printf("%s[%zu,%lu]",
                   comma ? "," : "",
                   id,
                   s->u[id].tasks);
            comma = true;
        }
    }
    puts("]}");
}

static void require_fields(int read, int expected) {
    if (read != expected) {
        fputs("Incomplete or invalid workload input\n", stderr);
        exit(EXIT_FAILURE);
    }
}

static void read_input(Engine *s) {
    require_fields(scanf("%lu %lu", &s->cap[0], &s->cap[1]), 2);
    long double numerator;
    long double denominator;
    require_fields(scanf("%Lf/%Lf", &numerator, &denominator), 2);
    s->reserve = numerator / denominator;
    require_fields(scanf("%lf %lf", &s->horizon, &s->seconds_per_unit), 2);
    require_fields(scanf("%zu %zu", &s->ninitial, &s->ne), 2);
    s->n = s->ninitial + s->ne;
    size_t allocation = s->n ? s->n : 1;
    s->u = calloc(allocation, sizeof(*s->u));
    s->changes = calloc(allocation, sizeof(*s->changes));
    s->events = calloc(s->ne ? s->ne : 1, sizeof(*s->events));
    s->active = calloc(allocation, sizeof(*s->active));
    s->work_ids = calloc(allocation, sizeof(*s->work_ids));
    if (!s->ops->dpdrf) {
        s->heap = calloc(allocation, sizeof(*s->heap));
    }
    for (size_t id = 0; id < s->n; id++) {
        s->u[id].first = NAN;
        s->u[id].arrival = NAN;
        s->u[id].position = SIZE_MAX;
    }
    for (size_t id = 0; id < s->ninitial; id++) {
        User *u = &s->u[id];
        require_fields(scanf("%lu %lu", &u->d[0], &u->d[1]), 2);
        u->live = true;
        u->arrival = 0.0;
        u->last = 0.0;
    }
    for (size_t index = 0; index < s->ne; index++) {
        Event *event = &s->events[index];
        unsigned long first;
        unsigned long second;
        require_fields(scanf("%lf %c %zu %lu %lu",
              &event->time,
              &event->kind,
              &event->id,
              &first,
              &second), 5);
        if (event->kind == 'A') {
            s->u[event->id].d[0] = first;
            s->u[event->id].d[1] = second;
        }
    }
    for (size_t id = 0; id < s->ninitial; id++) {
        set_weight(s, &s->u[id]);
        s->active[id] = id;
        s->u[id].position = id;
    }
    s->pooln = s->ninitial;
    s->initial = true;
}

static void finish(Engine *s) {
    char utilization[2][64];
    char busy[64];
    for (int resource = 0; resource < 2; resource++) {
        if (s->now) {
            snprintf(utilization[resource], 64, "%.17g",
                     100.0 * s->area[resource] / s->now);
        }
        else {
            strcpy(utilization[resource], "null");
        }
    }
    double observed_seconds = s->now * s->seconds_per_unit;
    if (observed_seconds) {
        snprintf(busy, 64, "%.17g",
                 100.0 * s->busy_observed_seconds / observed_seconds);
    }
    else {
        strcpy(busy, "null");
    }
    printf("{\"type\":\"summary\",\"horizon\":%.17g,"
           "\"failed\":%d,\"initial_completed\":%d,"
           "\"used\":[%lu,%lu],"
           "\"utilization_percent\":[%s,%s],"
           "\"full_attempts\":%lu,\"full_completions\":%lu,"
           "\"drf_steps\":%lu,\"starts_excluding_initial\":%lu,"
           "\"initial_starts\":%lu,\"scheduler_stops\":%lu,"
           "\"departure_stops\":%lu,"
           "\"scheduler_busy_percent\":%s,"
           "\"event_delay_mean\":%.17g,"
           "\"event_delay_max\":%.17g,"
           "\"arrival_resets\":%lu,\"departure_resets\":%lu,"

           "\"clock_calibration\":{\"baseline_seconds\":%.17g,"
           "\"samples\":%d,\"trim_each_tail\":%d},\"operation_timing\":{",
           s->now,
           s->failed,
           !s->initial,
           s->used[0],
           s->used[1],
           utilization[0],
           utilization[1],
           s->attempts,
           s->completions,
           s->steps,
           s->starts,
           s->initial_starts,
           s->stops,
           s->departure_stops,
           busy,
           s->index ? s->event_delay_total / (double)s->index : 0.0,
           s->event_delay_max,
           s->arrival_resets,
           s->departure_resets,
           s->clock_baseline_seconds,
           CLOCK_SAMPLES,
           CLOCK_TRIM);
    for (int operation = 0; operation < OPERATION_COUNT; operation++) {
        printf("%s\"%s\":{\"count\":%lu,\"seconds\":%.17g,"
               "\"raw_seconds\":%.17g,\"zeroed_count\":%lu}",
               operation ? "," : "",
               operation_name[operation],
               s->operation_count[operation],
               s->operation_seconds[operation],
               s->raw_operation_seconds[operation],
               s->clock_zeroed_count[operation]);
    }
    putchar('}');
    if (s->now > 10) {
        double window = s->now - 10;
        printf(",\"after_10\":{\"utilization_percent\":[%.17g,%.17g],"
               "\"scheduler_busy_percent\":%.17g}",
               100 * s->area_after_10[0] / window,
               100 * s->area_after_10[1] / window,
               100 * s->busy_after_10_seconds / (window * s->seconds_per_unit));
    }
    puts("}");
    for (size_t id = 0; id < s->n; id++) {
        User *u = &s->u[id];
        if (isnan(u->arrival)) {
            continue;
        }
        if (u->live) {
            touch(u, s->now);
        }
        double share = fmax((double)u->d[0] / s->cap[0],
                            (double)u->d[1] / s->cap[1]);
        printf("{\"type\":\"user\",\"user_id\":%zu,"
               "\"integrated_tasks\":%.17g,"
               "\"integrated_share\":%.17g,"
               "\"zero_service_duration\":%.17g,"
               "\"terminal_tasks\":%lu,\"completed\":%d,"
               "\"arrival\":%.17g,\"end\":%.17g,"
               "\"waiting_to_first\":",
               id,
               u->integral,
               u->integral * share,
               u->zero,
               u->tasks,
               !u->live,
               u->arrival,
               u->last);
        if (isnan(u->first)) {
            printf("null");
        }
        else {
            printf("%.17g", u->first - u->arrival);
        }
        double wait_end = isnan(u->first) ? u->last : u->first;
        double observed_wait = wait_end - u->arrival;
        double resource_wait = u->wait_resources;
        if (u->blocked_for_first) {
            resource_wait += fmax(0, wait_end - u->blocked_since);
        }
        double scheduling_wait = fmax(0, observed_wait - u->wait_busy - resource_wait);
        printf(",\"wait_observed\":%.17g,\"wait_scheduler_busy\":%.17g,"
               "\"wait_scheduling\":%.17g,\"wait_resources\":%.17g",
               observed_wait, u->wait_busy, scheduling_wait, resource_wait);
        printf(",\"d_1\":%lu,\"d_2\":%lu,\"ds\":%.17g,"
               "\"initial\":%d,\"never_served\":%d,"
               "\"observed_duration\":%.17g,"
               "\"terminal_share\":%.17g,\"average_share\":",
               u->d[0],
               u->d[1],
               share,
               id < s->ninitial,
               isnan(u->first),
               u->last - u->arrival,
               u->tasks * share);
        if (u->last > u->arrival) {
            printf("%.17g",
                   u->integral * share / (u->last - u->arrival));
        }
        else {
            printf("null");
        }
        puts("}");
    }
}

static void cleanup(Engine *s) {
    free(s->u);
    free(s->changes);
    free(s->events);
    free(s->active);
    free(s->heap);
    free(s->work_ids);
}

int scheduler_main(const SchedulerOps *ops, int argc) {
    Engine s = {0};
    s.ops = ops;
    s.verbose = argc > 1;
    read_input(&s);
    calibrate_clock(&s);
    s.ops->start_full(&s, false);
    while (!s.failed && s.now < s.horizon) {
        safe_boundary(&s);
        if (s.failed || s.now >= s.horizon) {
            break;
        }
        if (s.ops->run_step && s.ops->run_step(&s)) {
            snapshot(&s, "operation");
            continue;
        }
        if (s.index >= s.ne || s.events[s.index].time >= s.horizon) {
            advance(&s, s.horizon);
            break;
        }
        advance(&s, fmax(s.now, s.events[s.index].time));
        safe_boundary(&s);
        snapshot(&s, "external");
    }
    finish(&s);
    cleanup(&s);
    return 0;
}
