#ifndef DPDRF_SCHEDULER_INTERNAL_H
#define DPDRF_SCHEDULER_INTERNAL_H

#include <assert.h>
#include <errno.h>
#include <gmp.h>
#include <limits.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    unsigned long d[2], tasks, candidate;
    mpz_t weight;
    bool live, pool, initial, seen, completed;
    size_t position;
    double arrival,last,integral,zero,first,end;
} User;
typedef struct {
    double time;
    char kind;
    size_t id;
    unsigned long d[2];
} Event;
typedef struct {
    size_t n;
    double value[5];
} Cost;
typedef enum { IDLE, FULL, RESET, STEP, DISPATCH } Action;

typedef struct Engine Engine;
typedef struct SchedulerOps SchedulerOps;
struct SchedulerOps {
    bool dpdrf;
    bool extended_dpdrf;
    void (*start_full)(Engine *, bool departure);
    void (*arrival)(Engine *, size_t id);
    void (*departure)(Engine *, size_t id);
    void (*dispatch_idle)(Engine *);
    void (*full_complete)(Engine *);
    void (*reset_complete)(Engine *);
    void (*step_complete)(Engine *);
};
struct Engine {
    const SchedulerOps *ops;
    User *u;
    size_t n, ninitial, *heap, hn, *blocked, bn, *order, *active, *queue, qhead,qtail, snapshot_n;
    Event *events;
    size_t ne, index, action_id, pooln;
    Cost *cost;
    size_t nc;
    mpq_t cap[2], reserve, target, candidate_target, candidate_k, cutoff, candidate_cutoff;
    mpz_t ratio_num,ratio_den,cmpa,cmpb;
    unsigned long limit[2],used[2],reference[2];
    bool initial, filling, resetting, wake, failed, has_cutoff, candidate_has_cutoff;
    Action action;
    char event_kind;
    double now,done,horizon,busy,area[2];
    unsigned long attempts,completions,steps,starts,stops,initial_starts,departure_stops;
    unsigned long arrival_resets,departure_resets;
    size_t max_queue;
    bool verbose;
};

#define REQUIRE(c,msg) do { if (!(c)) { fprintf(stderr,"%s\n",msg); exit(2); } } while(0)

extern const SchedulerOps nrdrf_scheduler;
extern const SchedulerOps rdrf_scheduler;
extern const SchedulerOps dpdrf_scheduler;
extern const SchedulerOps plain_dpdrf_scheduler;

void *alloc(size_t n, size_t size);
bool fits(Engine *s, User *u, unsigned long count);
void change(Engine *s, size_t id, unsigned long count);
int compare(Engine *s, size_t a, size_t b, bool candidate);
void push(Engine *s, size_t id);
size_t pop(Engine *s);
void heapify(Engine *s);
void full_record(Engine *s);
void sort(Engine *s, size_t *v, size_t *tmp, size_t lo, size_t hi);
void schedule(Engine *s, Action action, int key);
unsigned long proposal(mpq_t target, mpz_t weight);
void set_weight(Engine *s, User *u);
void pool_add(Engine *s, size_t id);
void pool_remove(Engine *s, size_t id);
void full(Engine *s, bool departure);

void drf_start_full(Engine *s, bool departure);
void drf_arrival(Engine *s, size_t id);
void rdrf_arrival(Engine *s, size_t id);
void drf_dispatch_idle(Engine *s);
void drf_reset_complete(Engine *s);
void drf_step_complete(Engine *s);

void dpdrf_start_full(Engine *s, bool departure);
void dpdrf_arrival(Engine *s, size_t id);
void dpdrf_departure(Engine *s, size_t id);
void dpdrf_full_complete(Engine *s);

#endif
