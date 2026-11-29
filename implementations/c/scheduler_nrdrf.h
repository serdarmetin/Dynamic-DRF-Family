#ifndef DPDRF_SCHEDULER_NRDRF_H
#define DPDRF_SCHEDULER_NRDRF_H

#include <stdbool.h>
#include <stddef.h>

/* State retained for each initial or arriving user. */
typedef struct {
    unsigned long d[2];
    unsigned long tasks;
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

typedef enum { IDLE,  RESET,  STEP,  DISPATCH } Action;

typedef struct {
    User *u;
    Event *events;
    Cost *cost;
    size_t *heap;
    size_t *work_ids;
    size_t *active;
    size_t n;
    size_t ninitial;
    size_t ne;
    size_t index;
    size_t dispatched;
    size_t action_id;
    size_t hn;
    size_t bn;
    size_t pooln;
    size_t nc;
    size_t max_queue;
    unsigned long cap[2];
    unsigned long used[2];
    unsigned long attempts;
    unsigned long completions;
    unsigned long steps;
    unsigned long starts;
    unsigned long stops;
    unsigned long initial_starts;
    unsigned long departure_stops;
    unsigned long arrival_resets;
    bool initial;
    bool filling;
    bool resetting;
    bool wake;
    bool failed;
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
