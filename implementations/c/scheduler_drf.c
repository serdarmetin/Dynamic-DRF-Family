#include "scheduler_internal.h"

void drf_start_full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    for(size_t j=0;j<s->pooln;j++)change(s,s->active[j],0);
    s->filling=s->resetting=true;
    schedule(s,RESET,2);
}

void drf_arrival(Engine *s,size_t id) {
    pool_add(s,id);
    push(s,id);
    s->filling=true;
}

void rdrf_arrival(Engine *s,size_t id) {
    User *u=&s->u[id];
    pool_add(s,id);
    if(!s->filling&&!fits(s,u,1))full(s,false);
    else {
        push(s,id);
        s->filling=true;
    }
}

void drf_dispatch_idle(Engine *s) {
    if(s->wake) {
        for(size_t j=0;j<s->bn;j++)s->heap[s->hn++]=s->blocked[j];
        heapify(s);
        s->bn=0;
        s->wake=false;
        if(s->hn)s->filling=true;
    }
    if(s->hn) {
        s->action_id=pop(s);
        schedule(s,STEP,1);
    }
    else if(s->filling) {
        s->filling=false;
        if(s->resetting) {
            s->reference[0]=s->used[0];
            s->reference[1]=s->used[1];
            s->resetting=s->initial=false;
            s->completions++;
            full_record(s);
        }
    }
}

void drf_reset_complete(Engine *s) {
    s->hn=s->bn=0;
    for(size_t j=0;j<s->pooln;j++)s->heap[s->hn++]=s->active[j];
    heapify(s);
    s->wake=false;
}

void drf_step_complete(Engine *s) {
    User *u=&s->u[s->action_id];
    s->steps++;
    if(u->pool) {
        if(fits(s,u,1)) {
            REQUIRE(u->tasks<ULONG_MAX,"task count overflow");
            change(s,s->action_id,u->tasks+1);
            push(s,s->action_id);
        }
        else s->blocked[s->bn++]=s->action_id;
    }
}
