#define _GNU_SOURCE
#include <errno.h>
#include <limits.h>
#include <string.h>
#include <unistd.h>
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

static struct timespec add_seconds(struct timespec time, double seconds) {
    time.tv_sec += (time_t)floor(seconds);
    time.tv_nsec += (long)((seconds - floor(seconds)) * 1000000000.0);
    if (time.tv_nsec >= 1000000000L) {
        time.tv_sec++;
        time.tv_nsec -= 1000000000L;
    }
    if (time.tv_nsec < 0) {
        time.tv_sec--;
        time.tv_nsec += 1000000000L;
    }
    return time;
}

static void touch(User *u, double time) {
    double duration = time - u->last;
    u->integral += duration * (double)u->tasks;
    if (!u->tasks) {
        u->zero += duration;
    }
    u->last = time;
}

static void advance(Engine *s, double time) {
    double duration = time - s->now;
    for (int resource = 0; resource < 2; resource++) {
        s->area[resource] += duration * (double)s->used[resource] /
                             (double)s->cap[resource];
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

static int read_topology(int cpu, const char *field) {
    char path[128];
    snprintf(path, sizeof(path),
             "/sys/devices/system/cpu/cpu%d/topology/%s",
             cpu, field);
    FILE *stream = fopen(path, "r");
    int value = -1;
    if (stream) {
        fscanf(stream, "%d", &value);
        fclose(stream);
    }
    return value;
}

static void choose_cores(Engine *s) {
    cpu_set_t allowed;
    CPU_ZERO(&allowed);
    sched_getaffinity(0, sizeof(allowed), &allowed);
    s->scheduler_cpu = -1;
    s->controller_cpu = -1;
    for (int cpu = 0; cpu < CPU_SETSIZE; cpu++) {
        if (!CPU_ISSET(cpu, &allowed)) {
            continue;
        }
        if (s->scheduler_cpu < 0) {
            s->scheduler_cpu = cpu;
            continue;
        }
        int first_core = read_topology(s->scheduler_cpu, "core_id");
        int first_package = read_topology(s->scheduler_cpu, "physical_package_id");
        int core = read_topology(cpu, "core_id");
        int package = read_topology(cpu, "physical_package_id");
        if (core != first_core || package != first_package) {
            s->controller_cpu = cpu;
            break;
        }
    }
    if (s->controller_cpu < 0) {
        fputs("emulated timing requires two available physical CPU cores\n",
              stderr);
        exit(2);
    }
}

static void pin_thread(int cpu) {
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(cpu, &set);
    if (pthread_setaffinity_np(pthread_self(), sizeof(set), &set)) {
        fputs("could not pin timing thread to its CPU core\n", stderr);
        exit(2);
    }
}

static void *controller_main(void *argument) {
    Engine *s = argument;
    pin_thread(s->controller_cpu);
    pthread_mutex_lock(&s->timer_mutex);
    while (!s->timer_stop) {
        while (!s->timer_armed && !s->timer_stop) {
            pthread_cond_wait(&s->timer_condition, &s->timer_mutex);
        }
        if (s->timer_stop) {
            break;
        }
        unsigned long generation = s->timer_generation;
        struct timespec deadline = s->timer_deadline;
        int result = 0;
        while (s->timer_armed &&
               generation == s->timer_generation &&
               !s->timer_stop &&
               result != ETIMEDOUT) {
            result = pthread_cond_timedwait(&s->timer_condition,
                                            &s->timer_mutex,
                                            &deadline);
        }
        if (result == ETIMEDOUT &&
            s->timer_armed &&
            generation == s->timer_generation) {
            atomic_store_explicit(&s->event_due, true,
                                  memory_order_release);
            s->timer_armed = false;
        }
    }
    pthread_mutex_unlock(&s->timer_mutex);
    return NULL;
}

static void timer_arm(Engine *s) {
    atomic_store_explicit(&s->event_due, false, memory_order_release);
    if (s->index >= s->ne || s->events[s->index].time > s->horizon) {
        return;
    }
    double delay = (s->events[s->index].time - s->epoch_time) *
                   s->seconds_per_unit;
    pthread_mutex_lock(&s->timer_mutex);
    s->timer_deadline = add_seconds(s->epoch, delay);
    s->timer_generation++;
    s->timer_armed = true;
    pthread_cond_signal(&s->timer_condition);
    pthread_mutex_unlock(&s->timer_mutex);
}

static void timer_disarm(Engine *s) {
    pthread_mutex_lock(&s->timer_mutex);
    s->timer_armed = false;
    s->timer_generation++;
    pthread_cond_signal(&s->timer_condition);
    pthread_mutex_unlock(&s->timer_mutex);
}

void operation_begin(Engine *s, Operation operation) {
    (void)operation;
    clock_gettime(CLOCK_MONOTONIC, &s->operation_started);
}

void operation_end(Engine *s, Operation operation) {
    struct timespec finished;
    clock_gettime(CLOCK_MONOTONIC, &finished);
    double duration = seconds_between(s->operation_started, finished);
    s->operation_seconds[operation] += duration;
    s->operation_count[operation]++;
    double start = seconds_between(s->epoch, s->operation_started);
    double observed = (s->horizon - s->epoch_time) * s->seconds_per_unit - start;
    if (observed > duration) {
        observed = duration;
    }
    if (observed > 0.0) {
        s->busy_observed_seconds += observed;
    }
    double completion = s->epoch_time +
                        seconds_between(s->epoch, finished) / s->seconds_per_unit;
    advance(s, fmin(s->horizon, completion));
    for (size_t i = 0; i < s->change_count; i++) {
        AllocationChange change = s->changes[i];
        User *u = &s->u[change.id];
        unsigned long count = u->tasks;
        u->tasks = change.previous;
        if (completion <= s->horizon) commit_change(s, u, count);
    }
    s->change_count = 0;
}

static void external(Engine *s) {
    Event *event = &s->events[s->index++];
    User *u = &s->u[event->id];
    double delay = s->now - event->time;
    if (delay > 0.0) {
        s->event_delay_total += delay;
        if (delay > s->event_delay_max) {
            s->event_delay_max = delay;
        }
    }
    timer_disarm(s);
    timer_arm(s);
    if (event->kind == 'A') {
        u->live = true;
        u->arrival = event->time;
        u->last = event->time;
        if (s->ops->arrival) {
            s->ops->arrival(s, event->id);
        }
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
        if (s->ops->departure) {
            s->ops->departure(s, event->id);
        }
    }
}

void safe_boundary(Engine *s) {
    if (s->failed || s->now >= s->horizon || s->index >= s->ne ||
        s->events[s->index].time >= s->horizon) return;

    bool signalled = atomic_load_explicit(&s->event_due, memory_order_acquire);
    struct timespec boundary;
    clock_gettime(CLOCK_MONOTONIC, &boundary);
    double time = s->epoch_time +
                  seconds_between(s->epoch, boundary) / s->seconds_per_unit;
    advance(s, fmin(s->horizon, fmax(s->now, time)));
    // A boundary can beat the controller's wake-up after the deadline.
    if (s->now < s->horizon &&
        (signalled || s->events[s->index].time <= s->now)) {
        do {
            external(s);
        } while (!s->failed && s->now < s->horizon && s->index < s->ne &&
                 s->events[s->index].time <= s->now);
    }
}

static void resume_clock(Engine *s) {
    s->epoch_time = s->now;
    clock_gettime(CLOCK_MONOTONIC, &s->epoch);
    timer_arm(s);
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

static void read_input(Engine *s) {
    scanf("%lu %lu", &s->cap[0], &s->cap[1]);
    long double numerator;
    long double denominator;
    scanf("%Lf/%Lf", &numerator, &denominator);
    s->reserve = numerator / denominator;
    scanf("%lf %lf", &s->horizon, &s->seconds_per_unit);
    scanf("%zu %zu", &s->ninitial, &s->ne);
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
        scanf("%lu %lu", &u->d[0], &u->d[1]);
        u->live = true;
        u->arrival = 0.0;
        u->last = 0.0;
    }
    for (size_t index = 0; index < s->ne; index++) {
        Event *event = &s->events[index];
        unsigned long first;
        unsigned long second;
        scanf("%lf %c %zu %lu %lu",
              &event->time,
              &event->kind,
              &event->id,
              &first,
              &second);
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
    atomic_init(&s->event_due, false);
}

static void start_controller(Engine *s) {
    choose_cores(s);
    pin_thread(s->scheduler_cpu);
    pthread_mutex_init(&s->timer_mutex, NULL);
    pthread_condattr_t attributes;
    pthread_condattr_init(&attributes);
    pthread_condattr_setclock(&attributes, CLOCK_MONOTONIC);
    pthread_cond_init(&s->timer_condition, &attributes);
    pthread_condattr_destroy(&attributes);
    pthread_create(&s->controller, NULL, controller_main, s);
}

static void stop_controller(Engine *s) {
    pthread_mutex_lock(&s->timer_mutex);
    s->timer_stop = true;
    s->timer_armed = false;
    pthread_cond_signal(&s->timer_condition);
    pthread_mutex_unlock(&s->timer_mutex);
    pthread_join(s->controller, NULL);
    pthread_cond_destroy(&s->timer_condition);
    pthread_mutex_destroy(&s->timer_mutex);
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
           "\"scheduler_cpu\":%d,\"controller_cpu\":%d,"
           "\"operation_timing\":{",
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
           s->scheduler_cpu,
           s->controller_cpu);
    for (int operation = 0; operation < OPERATION_COUNT; operation++) {
        printf("%s\"%s\":{\"count\":%lu,\"seconds\":%.17g}",
               operation ? "," : "",
               operation_name[operation],
               s->operation_count[operation],
               s->operation_seconds[operation]);
    }
    puts("}}");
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
    start_controller(&s);
    resume_clock(&s);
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
        if (s.index >= s.ne || s.events[s.index].time > s.horizon) {
            advance(&s, s.horizon);
            break;
        }
        timer_disarm(&s);
        advance(&s, fmax(s.now, s.events[s.index].time));
        resume_clock(&s);
        safe_boundary(&s);
        snapshot(&s, "external");
    }
    stop_controller(&s);
    finish(&s);
    cleanup(&s);
    return 0;
}
