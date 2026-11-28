/* Exact two-resource policies and shared finite-computation event engine.
 * Input/output contract and clock semantics: README.md. No calibration runs. */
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
#define REQUIRE(c,msg) do { if (!(c)) { fprintf(stderr,"%s\n",msg); exit(2); } } while(0)
typedef struct {
    unsigned long d[2], tasks, candidate;
    mpz_t weight;
    bool live, pool, initial, seen, completed;
    size_t position;
    double arrival,last,integral,zero,first,end;
}
User;
typedef struct {
    double time;
    char kind;
    size_t id;
    unsigned long d[2];
}
Event;
typedef struct {
    size_t n;
    double value[5];
}
Cost;
typedef enum {
    IDLE, FULL, RESET, STEP, DISPATCH
}
Action;
typedef struct {
    User *u;
    size_t n, ninitial, *heap, hn, *blocked, bn, *order, *active, *queue, qhead,qtail, snapshot_n;
    Event *events;
    size_t ne, index, action_id, pooln;
    Cost *cost;
    size_t nc;
    mpq_t cap[2], reserve, target, candidate_target, candidate_k, cutoff, candidate_cutoff;
    mpz_t ratio_num,ratio_den,cmpa,cmpb;
    unsigned long limit[2],used[2],reference[2];
    bool dp, plain, resets, initial, filling, resetting, wake, failed, has_cutoff, candidate_has_cutoff;
    Action action;
    char event_kind;
    double now,done,horizon,busy,area[2];
    unsigned long attempts,completions,steps,starts,stops,initial_starts,departure_stops;
    unsigned long arrival_resets,departure_resets;
    size_t max_queue;
    bool verbose;
}
Engine;
static void *alloc(size_t n,size_t size) {
    REQUIRE(!size||n<=SIZE_MAX/size,"allocation overflow");
    void *p=calloc(n?n:1,size);
    REQUIRE(p,"out of memory");
    return p;
}
static void rational(mpq_t x) {
    char s[4096];
    REQUIRE(scanf("%4095s",s)==1,"missing rational");
    REQUIRE(mpq_set_str(x,s,10)==0&&mpz_sgn(mpq_denref(x))!=0,"invalid rational");
    mpq_canonicalize(x);
}
static void touch(User *u,double t) {
    double dt=t-u->last;
    assert(dt>=0);
    u->integral+=dt*(double)u->tasks;
    if(!u->tasks)u->zero+=dt;
    u->last=t;
}
static void advance(Engine *s,double t) {
    assert(t>=s->now);
    double dt=t-s->now;
    for(int r=0;r<2;r++)s->area[r]+=dt*(double)s->used[r]/mpq_get_d(s->cap[r]);
    if(s->action!=IDLE)s->busy+=dt;
    s->now=t;
}
static bool fits(Engine *s,User *u,unsigned long count) {
    for(int r=0;r<2;r++)if(u->d[r]&&count>(s->limit[r]-s->used[r])/u->d[r])return false;
    return true;
}
static void change(Engine *s,size_t id,unsigned long count) {
    User *u=&s->u[id];
    touch(u,s->now);
    if(count>u->tasks) {
        unsigned long delta=count-u->tasks;
        assert(fits(s,u,delta));
        if(s->initial)s->initial_starts+=delta;
        else s->starts+=delta;
        for(int r=0;r<2;r++)s->used[r]+=delta*u->d[r];
    }
    else {
        unsigned long delta=u->tasks-count;
        s->stops+=delta;
        for(int r=0;r<2;r++)s->used[r]-=delta*u->d[r];
    }
    u->tasks=count;
    if(count&&isnan(u->first))u->first=s->now;
}
static int compare(Engine *s,size_t a,size_t b,bool candidate) {
    User *x=&s->u[a],*y=&s->u[b];
    mpz_mul_ui(s->cmpa,x->weight,candidate?x->candidate:x->tasks);
    mpz_mul_ui(s->cmpb,y->weight,candidate?y->candidate:y->tasks);
    int c=mpz_cmp(s->cmpa,s->cmpb);
    return c?c:(a>b)-(a<b);
}
static void push(Engine *s,size_t id) {
    assert(s->hn<s->n);
    size_t k=s->hn++;
    while(k) {
        size_t parent=(k-1)/2;
        if(compare(s,s->heap[parent],id,false)<=0)break;
        s->heap[k]=s->heap[parent];
        k=parent;
    }
    s->heap[k]=id;
}
static size_t pop(Engine *s) {
    assert(s->hn);
    size_t result=s->heap[0],id=s->heap[--s->hn],k=0;
    while(2*k+1<s->hn) {
        size_t c=2*k+1;
        if(c+1<s->hn&&compare(s,s->heap[c+1],s->heap[c],false)<0)c++;
        if(compare(s,id,s->heap[c],false)<=0)break;
        s->heap[k]=s->heap[c];
        k=c;
    }
    if(s->hn)s->heap[k]=id;
    return result;
}
static void heapify(Engine *s) {
    for(size_t start=s->hn/2;start>0;start--) {
        size_t k=start-1,id=s->heap[k];
        while(2*k+1<s->hn) {
            size_t child=2*k+1;
            if(child+1<s->hn&&compare(s,s->heap[child+1],s->heap[child],false)<0)child++;
            if(compare(s,id,s->heap[child],false)<=0)break;
            s->heap[k]=s->heap[child];
            k=child;
        }
        s->heap[k]=id;
    }
}
static void full_record(Engine *s) {
    printf("{\"type\":\"full_completed\",\"time\":%.17g,\"used\":[%lu,%lu],\"area\":[%.17g,%.17g],\"residual_percent\":[%.17g,%.17g]}\n",
    s->now,s->used[0],s->used[1],s->area[0],s->area[1],
    100*(1-(double)s->used[0]/mpq_get_d(s->cap[0])),100*(1-(double)s->used[1]/mpq_get_d(s->cap[1])));
}
/* Stable merge sort avoids a process-global qsort comparator. */
static void sort(Engine *s,size_t *v,size_t *tmp,size_t lo,size_t hi) {
    if(hi-lo<2)return;
    size_t mid=lo+(hi-lo)/2;
    sort(s,v,tmp,lo,mid);
    sort(s,v,tmp,mid,hi);
    size_t a=lo,b=mid,k=lo;
    while(a<mid||b<hi)tmp[k++]=(b==hi||(a<mid&&compare(s,v[a],v[b],true)<=0))?v[a++]:v[b++];
    memcpy(v+lo,tmp+lo,(hi-lo)*sizeof(*v));
}
static double cost(Engine *s,int key) {
    size_t n=s->pooln?s->pooln:1;
    Cost *a=&s->cost[0],*b=&s->cost[s->nc-1];
    if(n<=a->n)return a->value[key]*(double)n/(double)a->n;
    if(n>=b->n)return b->value[key]*(double)n/(double)b->n;
    for(size_t j=1;j<s->nc;j++)if(n<=s->cost[j].n) {
        a=&s->cost[j-1];
        b=&s->cost[j];
        double f=(double)(n-a->n)/(double)(b->n-a->n);
        return (1-f)*a->value[key]+f*b->value[key];
    }
    abort();
}
static void schedule(Engine *s,Action action,int key) {
    assert(s->action==IDLE);
    s->action=action;
    s->done=s->now+cost(s,key);
    REQUIRE(isfinite(s->done),"controller clock overflow");
}
static unsigned long proposal(mpq_t target,mpz_t weight) {
    mpz_t den,q;
    mpz_inits(den,q,NULL);
    mpz_mul(den,mpq_denref(target),weight);
    mpz_fdiv_q(q,mpq_numref(target),den);
    REQUIRE(mpz_fits_ulong_p(q),"task count exceeds unsigned long");
    unsigned long count=mpz_get_ui(q);
    mpz_clears(den,q,NULL);
    return count;
}
static void set_weight(Engine *s,User *u) {
    mpz_mul_ui(u->weight,s->ratio_den,u->d[0]);
    mpz_mul_ui(s->cmpa,s->ratio_num,u->d[1]);
    if(mpz_cmp(s->cmpa,u->weight)>0)mpz_set(u->weight,s->cmpa);
}
static void pool_add(Engine *s,size_t id) {
    User *u=&s->u[id];
    assert(!u->pool);
    u->pool=true;
    u->position=s->pooln;
    s->active[s->pooln++]=id;
}
static void pool_remove(Engine *s,size_t id) {
    User *u=&s->u[id];
    if(!u->pool)return;
    size_t moved=s->active[--s->pooln];
    s->active[u->position]=moved;
    s->u[moved].position=u->position;
    u->pool=false;
}
static void full(Engine *s,bool departure) {
    if(!s->initial) {
        s->attempts++;
        if(departure)s->departure_resets++;
        else s->arrival_resets++;
    }
    if(!s->dp) {
        for(size_t j=0;j<s->pooln;j++)change(s,s->active[j],0);
        s->filling=s->resetting=true;
        schedule(s,RESET,2);
        return;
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
        if(!s->plain) {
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
    }
    mpq_clears(totals[0],totals[1],q,t,ceiling,NULL);
    mpz_clear(pivot);
    schedule(s,FULL,0);
}
static void dispatch(Engine *s) {
    if(s->failed||s->action!=IDLE)return;
    if(s->qhead<s->qtail) {
        Event *e=&s->events[s->queue[s->qhead++]];
        s->action_id=e->id;
        s->event_kind=e->kind;
        schedule(s,DISPATCH,s->dp?3:4);
    }
    else if(!s->dp) {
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
}
static void external(Engine *s) {
    Event *e=&s->events[s->index];
    User *u=&s->u[e->id];
    advance(s,e->time);
    if(e->kind=='A') {
        set_weight(s,u);
        u->live=u->seen=true;
        u->arrival=u->last=s->now;
    }
    else {
        assert(u->live);
        touch(u,s->now);
        u->live=false;
        u->completed=true;
        u->end=s->now;
        for(int r=0;r<2;r++) {
            s->used[r]-=u->tasks*u->d[r];
        }
        s->departure_stops+=u->tasks;
        pool_remove(s,e->id);
        s->wake=true;
    }
    s->queue[s->qtail++]=s->index++;
    size_t pending=s->qtail-s->qhead;
    if(pending>s->max_queue)s->max_queue=pending;
}
static void complete(Engine *s) {
    advance(s,s->done);
    Action action=s->action;
    s->action=IDLE;
    s->done=INFINITY;
    User *u=&s->u[s->action_id];
    if(action==FULL) {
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
    else if(action==RESET) {
        s->hn=s->bn=0;
        for(size_t j=0;j<s->pooln;j++)s->heap[s->hn++]=s->active[j];
        heapify(s);
        s->wake=false;
    }
    else if(action==STEP) {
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
    else if(action==DISPATCH) {
        if(s->event_kind=='D') {
            if(s->dp&&s->pooln&&!s->filling&&(s->reference[0]||s->reference[1])) {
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
        else if(u->live) {
            pool_add(s,s->action_id);
            if(!s->dp) {
                if(s->resets&&!s->filling&&!fits(s,u,1))full(s,false);
                else {
                    push(s,s->action_id);
                    s->filling=true;
                }
            }
            else {
                unsigned long g=proposal(s->target,u->weight);
                if(!g||!fits(s,u,g))full(s,false);
                else {
                    mpz_mul_ui(s->cmpa,u->weight,g);
                    mpq_t q;
                    mpq_init(q);
                    mpq_set_z(q,s->cmpa);
                    if(s->has_cutoff&&mpq_cmp(q,s->cutoff)<=0&&g<ULONG_MAX&&fits(s,u,g+1))g++;
                    mpq_clear(q);
                    change(s,s->action_id,g);
                }
            }
        }
    }
    for(int r=0;r<2;r++)assert(s->used[r]<=s->limit[r]);
}
static void snapshot(Engine *s,const char *type) {
    if(!s->verbose)return;
    printf("{\"type\":\"%s\",\"time\":%.17g,\"used\":[%lu,%lu],\"counts\":[",type,s->now,s->used[0],s->used[1]);
    bool comma=false;
    for(size_t j=0;j<s->n;j++)if(s->u[j].live) {
        printf("%s[%zu,%lu]",comma?",":"",j,s->u[j].tasks);
        comma=true;
    }
    puts("]}");
}
static void read_input(Engine *s) {
    char version[40],policy[40];
    REQUIRE(scanf("%39s %39s",version,policy)==2&&!strcmp(version,"DPDRF_C_V1"),"invalid header");
    REQUIRE(!strcmp(policy,"dpdrf")||!strcmp(policy,"plain")||!strcmp(policy,"rdrf")||!strcmp(policy,"nrdrf"),"invalid policy");
    s->dp=!strcmp(policy,"dpdrf")||!strcmp(policy,"plain");
    s->plain=!strcmp(policy,"plain");
    s->resets=!strcmp(policy,"rdrf");
    for(int r=0;r<2;r++) {
        mpq_init(s->cap[r]);
        rational(s->cap[r]);
        REQUIRE(mpq_sgn(s->cap[r])>0,"capacity must be positive");
        mpz_fdiv_q(s->cmpa,mpq_numref(s->cap[r]),mpq_denref(s->cap[r]));
        REQUIRE(mpz_fits_ulong_p(s->cmpa),"capacity too large");
        s->limit[r]=mpz_get_ui(s->cmpa);
    }
    mpq_t ratio;
    mpq_init(ratio);
    mpq_div(ratio,s->cap[0],s->cap[1]);
    mpz_set(s->ratio_num,mpq_numref(ratio));
    mpz_set(s->ratio_den,mpq_denref(ratio));
    mpq_clear(ratio);
    rational(s->reserve);
    REQUIRE(mpq_sgn(s->reserve)>=0&&mpq_cmp_ui(s->reserve,1,1)<0,"invalid reserve");
    REQUIRE(scanf("%lf %zu",&s->horizon,&s->nc)==2&&isfinite(s->horizon)&&s->horizon>0&&s->nc>0&&s->nc<100000,"invalid horizon/cost knots");
    s->cost=alloc(s->nc,sizeof(*s->cost));
    for(size_t j=0;j<s->nc;j++) {
        Cost *c=&s->cost[j];
        REQUIRE(scanf("%zu",&c->n)==1&&c->n>0&&(!j||c->n>s->cost[j-1].n),"invalid cost population");
        for(int k=0;k<5;k++)REQUIRE(scanf("%lf",&c->value[k])==1&&isfinite(c->value[k])&&c->value[k]>=0,"invalid cost");
    }
    REQUIRE(scanf("%zu %zu",&s->ninitial,&s->ne)==2&&s->ninitial>0&&s->ninitial<10000000&&s->ne<10000000,"invalid input sizes");
    s->n=s->ninitial+s->ne;
    s->u=alloc(s->n,sizeof(*s->u));
    s->events=alloc(s->ne,sizeof(*s->events));
    s->heap=alloc(s->n,sizeof(size_t));
    s->blocked=alloc(s->n,sizeof(size_t));
    s->order=alloc(s->n,sizeof(size_t));
    s->active=alloc(s->n,sizeof(size_t));
    s->queue=alloc(s->ne,sizeof(size_t));
    for(size_t j=0;j<s->n;j++) {
        mpz_init(s->u[j].weight);
        s->u[j].first=NAN;
    }
    size_t next=s->ninitial;
    bool *live=alloc(s->n,sizeof(bool));
    for(size_t j=0;j<s->ninitial;j++) {
        User *u=&s->u[j];
        REQUIRE(scanf("%lu %lu",&u->d[0],&u->d[1])==2&&(u->d[0]||u->d[1]),"invalid initial demand");
        live[j]=u->seen=u->live=u->pool=u->initial=true;
    }
    for(size_t j=0;j<s->ne;j++) {
        Event *e=&s->events[j];
        REQUIRE(scanf("%lf %c %zu %lu %lu",&e->time,&e->kind,&e->id,&e->d[0],&e->d[1])==5&&isfinite(e->time)&&e->time>=0&&(!j||e->time>=s->events[j-1].time),"invalid event/order");
        if(e->kind=='A') {
            REQUIRE(e->id==next&&(e->d[0]||e->d[1]),"arrivals need consecutive fresh IDs and positive demand");
            next++;
            live[e->id]=true;
            s->u[e->id].d[0]=e->d[0];
            s->u[e->id].d[1]=e->d[1];
        }
        else {
            REQUIRE(e->kind=='D'&&e->id<next&&live[e->id],"invalid departure");
            live[e->id]=false;
        }
    }
    free(live);
    for(size_t j=0;j<s->ninitial;j++) {
        set_weight(s,&s->u[j]);
        s->active[j]=j;
        s->u[j].position=j;
    }
    s->pooln=s->ninitial;
    s->initial=true;
    s->done=INFINITY;
}
static void finish(Engine *s) {
    char utilization[2][64],busy[64];
    for(int r=0;r<2;r++) {
        if(s->now)snprintf(utilization[r],64,"%.17g",100*s->area[r]/s->now);
        else strcpy(utilization[r],"null");
    }
    if(s->now)snprintf(busy,64,"%.17g",100*s->busy/s->now);
    else strcpy(busy,"null");
    printf("{\"type\":\"summary\",\"horizon\":%.17g,\"failed\":%d,\"initial_completed\":%d,\"used\":[%lu,%lu],\"utilization_percent\":[%s,%s],\"full_attempts\":%lu,\"full_completions\":%lu,\"drf_steps\":%lu,\"starts_excluding_initial\":%lu,\"initial_starts\":%lu,\"scheduler_stops\":%lu,\"departure_stops\":%lu,\"controller_busy_percent\":%s,\"max_pending_events\":%zu,\"arrival_resets\":%lu,\"departure_resets\":%lu}\n",s->now,s->failed,!s->initial,s->used[0],s->used[1],utilization[0],utilization[1],s->attempts,s->completions,s->steps,s->starts,s->initial_starts,s->stops,s->departure_stops,busy,s->max_queue,s->arrival_resets,s->departure_resets);
    for(size_t j=0;j<s->n;j++) {
        User *u=&s->u[j];
        if(!u->seen)continue;
        if(u->live) {
            touch(u,s->now);
            u->end=s->now;
        }
        double ds=fmax((double)u->d[0]/mpq_get_d(s->cap[0]),(double)u->d[1]/mpq_get_d(s->cap[1]));
        printf("{\"type\":\"user\",\"user_id\":%zu,\"integrated_tasks\":%.17g,\"integrated_share\":%.17g,\"zero_service_duration\":%.17g,\"terminal_tasks\":%lu,\"completed\":%d,\"arrival\":%.17g,\"end\":%.17g,\"waiting_to_first\":",j,u->integral,u->integral*ds,u->zero,u->tasks,u->completed,u->arrival,u->end);
        if(isnan(u->first))printf("null");
        else printf("%.17g",u->first-u->arrival);
        printf(",\"d_1\":%lu,\"d_2\":%lu,\"ds\":%.17g,\"initial\":%d,\"never_served\":%d,\"observed_duration\":%.17g,\"terminal_share\":%.17g,\"average_share\":",u->d[0],u->d[1],ds,u->initial,isnan(u->first),u->end-u->arrival,u->tasks*ds);
        if(u->end>u->arrival)printf("%.17g",u->integral*ds/(u->end-u->arrival));else printf("null");
        puts("}");
    }
}
static void cleanup(Engine *s) {
    for(size_t j=0;j<s->n;j++)mpz_clear(s->u[j].weight);
    for(int r=0;r<2;r++)mpq_clear(s->cap[r]);
    mpq_clears(s->reserve,s->target,s->candidate_target,s->candidate_k,s->cutoff,s->candidate_cutoff,NULL);
    mpz_clears(s->ratio_num,s->ratio_den,s->cmpa,s->cmpb,NULL);
    free(s->u);
    free(s->heap);
    free(s->blocked);
    free(s->order);
    free(s->active);
    free(s->queue);
    free(s->events);
    free(s->cost);
}
int main(int argc,char **argv) {
    Engine s= {
        0
    }
    ;
    REQUIRE(argc==1||(argc==2&&!strcmp(argv[1],"--states")),"usage: dpdrf [--states] < workload.txt");
    s.verbose=argc==2;
    mpq_inits(s.reserve,s.target,s.candidate_target,s.candidate_k,s.cutoff,s.candidate_cutoff,NULL);
    mpz_inits(s.ratio_num,s.ratio_den,s.cmpa,s.cmpb,NULL);
    read_input(&s);
    full(&s,false);
    for(;;) {
        dispatch(&s);
        double ext=s.index<s.ne?s.events[s.index].time:INFINITY;
        double t=fmin(ext,fmin(s.done,s.horizon));
        if(t==s.horizon) {
            advance(&s,t);
            break;
        }
        if(ext<=s.done) {
            external(&s);
            snapshot(&s,"external");
        }
        else {
            complete(&s);
            snapshot(&s,"completion");
        }
        if(s.failed)break;
    }
    finish(&s);
    cleanup(&s);
    return 0;
}
