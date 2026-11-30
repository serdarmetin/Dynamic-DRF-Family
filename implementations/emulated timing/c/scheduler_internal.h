#ifndef DPDRF_SCHEDULER_INTERNAL_H
#define DPDRF_SCHEDULER_INTERNAL_H

#define _GNU_SOURCE
#include <math.h>
#include <pthread.h>
#include <sched.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

typedef struct {
    unsigned long d[2];
    unsigned long tasks;
    unsigned long candidate;
    long double weight;
    bool live;
    size_t position;
    double arrival;
    double last;
    double integral;
    double zero;
    double first;
} User;

typedef struct {
    double time;
    char kind;
    size_t id;
} Event;

typedef struct {
    size_t id;
    unsigned long previous;
} AllocationChange;

typedef enum {
    DPDRF_FULL,
    DRF_STEP,
    DRF_RESET,
    DPDRF_DECISION,
    DRF_DECISION,
    DPDRF_APPLY,
    OPERATION_COUNT
} Operation;

typedef enum {
    DPDRF_IDLE,
    DPDRF_CALCULATING,
    DPDRF_APPLYING
} DpdrfPhase;

typedef enum { HANDOFF_NONE, HANDOFF_START, HANDOFF_EVENT, HANDOFF_IDLE } Handoff;

typedef struct Engine Engine;
typedef struct SchedulerOps SchedulerOps;

struct SchedulerOps {
    bool dpdrf;
    void (*start_full)(Engine *, bool departure);
    void (*arrival)(Engine *, size_t id);
    void (*departure)(Engine *, size_t id);
    bool (*run_step)(Engine *);
};

struct Engine {
    const SchedulerOps *ops;
    User *u;
    AllocationChange *changes;
    size_t change_count;
    Event *events;
    size_t n;
    size_t ninitial;
    size_t ne;
    size_t index;
    size_t pooln;
    size_t *active;
    size_t *heap;
    size_t hn;
    size_t *work_ids;
    size_t work_count;
    size_t action_id;
    long double reserve;
    long double target;
    long double candidate_target;
    long double cutoff;
    long double candidate_cutoff;
    unsigned long cap[2];
    unsigned long used[2];
    unsigned long reference[2];
    unsigned long committed[2];
    bool initial;
    bool filling;
    bool resetting;
    bool wake;
    bool failed;
    bool recompute;
    bool has_cutoff;
    bool candidate_has_cutoff;
    bool candidate_valid;
    bool verbose;
    DpdrfPhase dpdrf_phase;
    double now;
    double horizon;
    double seconds_per_unit;
    double area[2];
    double event_delay_total;
    double event_delay_max;
    double busy_observed_seconds;
    double operation_seconds[OPERATION_COUNT];
    unsigned long operation_count[OPERATION_COUNT];
    unsigned long attempts;
    unsigned long completions;
    unsigned long steps;
    unsigned long starts;
    unsigned long stops;
    unsigned long initial_starts;
    unsigned long departure_stops;
    unsigned long arrival_resets;
    unsigned long departure_resets;
    pthread_t controller;
    pthread_mutex_t timer_mutex;
    pthread_cond_t timer_condition;
    struct timespec timer_deadline;
    struct timespec epoch;
    double epoch_time;
    struct timespec operation_started;
    Handoff handoff;
    const Event *delivered;
    bool timer_armed;
    bool timer_stop;
    atomic_bool event_due;
    int scheduler_cpu;
    int controller_cpu;
};

bool fits(Engine *s, User *u, unsigned long count);
bool fits_pending(Engine *s, User *u, unsigned long count);
void change(Engine *s, size_t id, unsigned long count);
int compare(Engine *s, size_t a, size_t b, bool candidate);
void push(Engine *s, size_t id);
size_t pop(Engine *s);
void heapify(Engine *s);
void full_record(Engine *s);
void pool_add(Engine *s, size_t id);
void pool_remove(Engine *s, size_t id);
void sort(Engine *s, size_t *v, size_t *tmp, size_t lo, size_t hi);
void set_weight(Engine *s, User *u);
void operation_begin(Engine *s, Operation operation);
void operation_end(Engine *s, Operation operation);
void safe_boundary(Engine *s);
int scheduler_main(const SchedulerOps *ops, int argc);

#endif
