#include "scheduler_nrdrf.h"

static void nrdrf_start_full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    for(size_t j=0;j<s->pooln;j++)change(s,s->active[j],0);
    s->filling=s->resetting=true;
    schedule(s,RESET,2);
}

static void nrdrf_arrival(Engine *s,size_t id) {
    pool_add(s,id);
    push(s,id);
    s->filling=true;
}

static void nrdrf_dispatch_idle(Engine *s) {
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

static void nrdrf_reset_complete(Engine *s) {
    s->hn=s->bn=0;
    for(size_t j=0;j<s->pooln;j++)s->heap[s->hn++]=s->active[j];
    heapify(s);
    s->wake=false;
}

static void nrdrf_step_complete(Engine *s) {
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

const SchedulerOps nrdrf_scheduler={
    .dpdrf=false,
    .start_full=nrdrf_start_full,
    .arrival=nrdrf_arrival,
    .departure=NULL,
    .dispatch_idle=nrdrf_dispatch_idle,
    .full_complete=NULL,
    .reset_complete=nrdrf_reset_complete,
    .step_complete=nrdrf_step_complete
};


int main(int argc,char **argv) {
    return scheduler_main(&nrdrf_scheduler,argc,argv);
}
