#include "scheduler_rdrf.h"

static void rdrf_start_full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    for(size_t j=0;j<s->pooln;j++)change(s,s->active[j],0);
    s->filling=s->resetting=true;
    schedule(s,RESET,2);
}

static void rdrf_arrival(Engine *s,size_t id) {
    User *u=&s->u[id];
    pool_add(s,id);
    if(!s->filling&&!fits(s,u,1))s->ops->start_full(s,false);
    else {
        push(s,id);
        s->filling=true;
    }
}

static void rdrf_dispatch_idle(Engine *s) {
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

static void rdrf_reset_complete(Engine *s) {
    s->hn=s->work_count=0;
    for(size_t j=0;j<s->pooln;j++)s->heap[s->hn++]=s->active[j];
    heapify(s);
    s->wake=false;
}

static void rdrf_step_complete(Engine *s) {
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

const SchedulerOps rdrf_scheduler={
    .dpdrf=false,
    .start_full=rdrf_start_full,
    .arrival=rdrf_arrival,
    .departure=NULL,
    .dispatch_idle=rdrf_dispatch_idle,
    .full_complete=NULL,
    .reset_complete=rdrf_reset_complete,
    .step_complete=rdrf_step_complete
};


int main(int argc,char **argv) {
    (void)argv;
    return scheduler_main(&rdrf_scheduler,argc);
}

