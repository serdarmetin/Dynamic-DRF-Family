#include "scheduler_dpdrf.h"

static void dpdrf_start_full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    
    mpq_t totals[2],q,t,ceiling;
    mpq_inits(totals[0],totals[1],q,t,ceiling,NULL);
    mpz_t pivot;
    mpz_init_set_ui(pivot,0);
    size_t n=0;
    for(size_t j=0;j<s->pooln;j++) {
        size_t id=s->active[j];
        User *u=&s->u[id];
        s->order[n++]=id;
        if(mpz_cmp(u->weight,pivot)>0)mpz_set(pivot,u->weight);
        for(int r=0;r<2;r++) {
            mpq_set_ui(q,u->d[r],1);
            mpz_set(mpq_denref(q),u->weight);
            mpq_canonicalize(q);
            mpq_add(totals[r],totals[r],q);
        }
    }
    REQUIRE(n>0,"full allocation requires a nonempty pool");
    s->snapshot_n=n;
    bool first=true;
    for(int r=0;r<2;r++)if(mpq_sgn(totals[r])) {
        mpq_div(q,s->cap[r],totals[r]);
        if(first||mpq_cmp(q,s->candidate_target)<0)mpq_set(s->candidate_target,q);
        first=false;
    }
    mpq_set_z(q,pivot);
    mpq_div(s->candidate_k,s->candidate_target,q);
    s->candidate_has_cutoff=false;
    if(mpq_cmp_ui(s->candidate_k,1,1)>=0) {
        unsigned long used[2]= {
            0,0
        }
        ;
        for(size_t j=0;j<n;j++) {
            User *u=&s->u[s->order[j]];
            u->candidate=proposal(s->candidate_target,u->weight);
            for(int r=0;r<2;r++) {
                REQUIRE(!u->d[r]||u->candidate<=(s->limit[r]-used[r])/u->d[r],"candidate exceeds capacity");
                used[r]+=u->candidate*u->d[r];
            }
        }
        
            size_t *tmp=alloc(n,sizeof(*tmp));
            sort(s,s->order,tmp,0,n);
            free(tmp);
            for(size_t j=0;j<n;j++) {
                User *u=&s->u[s->order[j]];
                bool ok=true;
                for(int r=0;r<2;r++) {
                    mpq_set_ui(ceiling,1,1);
                    mpq_sub(ceiling,ceiling,s->reserve);
                    mpq_mul(ceiling,ceiling,s->cap[r]);
                    mpq_set_ui(t,used[r],1);
                    mpq_set_ui(q,u->d[r],1);
                    mpq_add(t,t,q);
                    if(mpq_cmp(t,ceiling)>0)ok=false;
                }
                if(ok) {
                    mpz_mul_ui(s->cmpa,u->weight,u->candidate);
                    mpq_set_z(s->candidate_cutoff,s->cmpa);
                    s->candidate_has_cutoff=true;
                    REQUIRE(u->candidate<ULONG_MAX,"task count overflow");
                    u->candidate++;
                    for(int r=0;r<2;r++)used[r]+=u->d[r];
                }
            }
        
    }
    mpq_clears(totals[0],totals[1],q,t,ceiling,NULL);
    mpz_clear(pivot);
    schedule(s,FULL,0);
}

static void dpdrf_arrival(Engine *s,size_t id) {
    User *u=&s->u[id];
    pool_add(s,id);
    unsigned long g=proposal(s->target,u->weight);
    if(!g||!fits(s,u,g))full(s,false);
    else {
        mpz_mul_ui(s->cmpa,u->weight,g);
        mpq_t q;
        mpq_init(q);
        mpq_set_z(q,s->cmpa);
        if(s->has_cutoff&&mpq_cmp(q,s->cutoff)<=0&&g<ULONG_MAX&&fits(s,u,g+1))g++;
        mpq_clear(q);
        change(s,id,g);
    }
}

static void dpdrf_departure(Engine *s,size_t id) {
    (void)id;
    if(s->pooln&&!s->filling&&(s->reference[0]||s->reference[1])) {
        bool dropped=true;
        for(int r=0;r<2;r++)if(s->reference[r]) {
            mpz_set_ui(s->cmpa,s->used[r]);
            mpz_mul_ui(s->cmpa,s->cmpa,10);
            mpz_set_ui(s->cmpb,s->reference[r]);
            mpz_mul_ui(s->cmpb,s->cmpb,9);
            if(mpz_cmp(s->cmpa,s->cmpb)>=0)dropped=false;
        }
        if(dropped)full(s,true);
    }
}

static void dpdrf_full_complete(Engine *s) {

        if(mpq_cmp_ui(s->candidate_k,1,1)<0) {
            s->failed=true;
            return;
        }
        for(size_t j=0;j<s->snapshot_n;j++) {
            size_t id=s->order[j];
            User *v=&s->u[id];
            if(v->live&&v->candidate<v->tasks)change(s,id,v->candidate);
        }
        for(size_t j=0;j<s->snapshot_n;j++) {
            size_t id=s->order[j];
            User *v=&s->u[id];
            if(v->live&&v->candidate>=v->tasks)change(s,id,v->candidate);
        }
        mpq_set(s->target,s->candidate_target);
        mpq_set(s->cutoff,s->candidate_cutoff);
        s->has_cutoff=s->candidate_has_cutoff;
        for(int r=0;r<2;r++) {
            s->reference[r]=s->used[r];
        }
        s->initial=false;
        s->completions++;
        full_record(s);
    
}


const SchedulerOps dpdrf_scheduler={
    .dpdrf=true,
    .start_full=dpdrf_start_full,
    .arrival=dpdrf_arrival,
    .departure=dpdrf_departure,
    .dispatch_idle=NULL,
    .full_complete=dpdrf_full_complete,
    .reset_complete=NULL,
    .step_complete=NULL
};


int main(int argc,char **argv) {
    return scheduler_main(&dpdrf_scheduler,argc,argv);
}
