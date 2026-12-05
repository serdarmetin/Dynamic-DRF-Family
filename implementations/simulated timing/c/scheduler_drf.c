#include "scheduler_drf.h"

static void drf_start_full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    for(size_t j=0;j<s->pooln;j++)change(s,s->active[j],0);
    s->filling=s->resetting=true;
    schedule(s,RESET,2);
}

static void drf_arrival(Engine *s,size_t id) {
    pool_add(s,id);
    push(s,id);
    s->filling=true;
}

static void drf_dispatch_idle(Engine *s) {
    if(s->wake) {
        for(size_t j=0;j<s->work_count;j++)s->heap[s->hn++]=s->work_ids[j];
        heapify(s);
        s->work_count=0;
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

static void drf_reset_complete(Engine *s) {
    s->hn=s->work_count=0;
    for(size_t j=0;j<s->pooln;j++)s->heap[s->hn++]=s->active[j];
    heapify(s);
    s->wake=false;
}

static void drf_step_complete(Engine *s) {
    User *u=&s->u[s->action_id];
    s->steps++;
    if(u->position!=SIZE_MAX) {
        if(fits(s,u,1)) {
            change(s,s->action_id,u->tasks+1);
            push(s,s->action_id);
        }
        else s->work_ids[s->work_count++]=s->action_id;
    }
}

const SchedulerOps drf_scheduler={
    .dpdrf=false,
    .start_full=drf_start_full,
    .arrival=drf_arrival,
    .departure=NULL,
    .dispatch_idle=drf_dispatch_idle,
    .full_complete=NULL,
    .reset_complete=drf_reset_complete,
    .step_complete=drf_step_complete
};


int main(int argc,char **argv) {
    (void)argv;
    return scheduler_main(&drf_scheduler,argc);
}

