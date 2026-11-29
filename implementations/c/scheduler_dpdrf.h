#ifndef DPDRF_SCHEDULER_DPDRF_H
#define DPDRF_SCHEDULER_DPDRF_H

#include <stdbool.h>
#include <stddef.h>

/* State retained for each initial or arriving user. */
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
    double end;
} User;

typedef struct {
    double time;
    char kind;
    size_t id;
} Event;

typedef struct {
    size_t n;
    double value[5];
} Cost;

typedef enum { IDLE,  FULL,  DISPATCH } Action;

typedef struct {
    User *u;
    Event *events;
    Cost *cost;
    size_t *work_ids;
    size_t *active;
    size_t n;
    size_t ninitial;
    size_t ne;
    size_t index;
    size_t dispatched;
    size_t action_id;
    size_t pool_snapshot_n;
    size_t pooln;
    size_t nc;
    size_t max_queue;
    unsigned long cap[2];
    unsigned long used[2];
    unsigned long reference[2];
    unsigned long attempts;
    unsigned long completions;
    unsigned long starts;
    unsigned long stops;
    unsigned long initial_starts;
    unsigned long departure_stops;
    unsigned long arrival_resets;
    unsigned long departure_resets;
    long double reserve;
    long double target;
    long double candidate_target;
    long double cutoff;
    long double candidate_cutoff;
    bool initial;
    bool failed;
    bool has_cutoff;
    bool candidate_has_cutoff;
    bool candidate_valid;
    bool verbose;
    Action action;
    char event_kind;
    double now;
    double done;
    double horizon;
    double busy;
    double area[2];
} Engine;

#endif
