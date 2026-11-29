/* Shared two-resource event engine. Policy implementations live in the
 * scheduler-specific source files. Input/output contract: README.md. */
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
#include "scheduler_internal.h"
#include "scheduler_nrdrf.h"
#include "scheduler_rdrf.h"
#include "scheduler_dpdrf.h"
#include "scheduler_plain_dpdrf.h"

void *alloc(size_t n,size_t size) {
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
bool fits(Engine *s,User *u,unsigned long count) {
    for(int r=0;r<2;r++)if(u->d[r]&&count>(s->limit[r]-s->used[r])/u->d[r])return false;
    return true;
}
void change(Engine *s,size_t id,unsigned long count) {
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
int compare(Engine *s,size_t a,size_t b,bool candidate) {
    User *x=&s->u[a],*y=&s->u[b];
    mpz_mul_ui(s->cmpa,x->weight,candidate?x->candidate:x->tasks);
    mpz_mul_ui(s->cmpb,y->weight,candidate?y->candidate:y->tasks);
    int c=mpz_cmp(s->cmpa,s->cmpb);
    return c?c:(a>b)-(a<b);
}
void push(Engine *s,size_t id) {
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
size_t pop(Engine *s) {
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
void heapify(Engine *s) {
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
void full_record(Engine *s) {
    printf("{\"type\":\"full_completed\",\"time\":%.17g,\"used\":[%lu,%lu],\"area\":[%.17g,%.17g],\"residual_percent\":[%.17g,%.17g]}\n",
    s->now,s->used[0],s->used[1],s->area[0],s->area[1],
    100*(1-(double)s->used[0]/mpq_get_d(s->cap[0])),100*(1-(double)s->used[1]/mpq_get_d(s->cap[1])));
}
/* Stable merge sort avoids a process-global qsort comparator. */
void sort(Engine *s,size_t *v,size_t *tmp,size_t lo,size_t hi) {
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
void schedule(Engine *s,Action action,int key) {
    assert(s->action==IDLE);
    s->action=action;
    s->done=s->now+cost(s,key);
    REQUIRE(isfinite(s->done),"controller clock overflow");
}
unsigned long proposal(mpq_t target,mpz_t weight) {
    mpz_t den,q;
    mpz_inits(den,q,NULL);
    mpz_mul(den,mpq_denref(target),weight);
    mpz_fdiv_q(q,mpq_numref(target),den);
    REQUIRE(mpz_fits_ulong_p(q),"task count exceeds unsigned long");
    unsigned long count=mpz_get_ui(q);
    mpz_clears(den,q,NULL);
    return count;
}
void set_weight(Engine *s,User *u) {
    mpz_mul_ui(u->weight,s->ratio_den,u->d[0]);
    mpz_mul_ui(s->cmpa,s->ratio_num,u->d[1]);
    if(mpz_cmp(s->cmpa,u->weight)>0)mpz_set(u->weight,s->cmpa);
}
void pool_add(Engine *s,size_t id) {
    User *u=&s->u[id];
    assert(!u->pool);
    u->pool=true;
    u->position=s->pooln;
    s->active[s->pooln++]=id;
}
void pool_remove(Engine *s,size_t id) {
    User *u=&s->u[id];
    if(!u->pool)return;
    size_t moved=s->active[--s->pooln];
    s->active[u->position]=moved;
    s->u[moved].position=u->position;
    u->pool=false;
}
void full(Engine *s,bool departure) {
    REQUIRE(s->ops&&s->ops->start_full,"scheduler is not configured");
    s->ops->start_full(s,departure);
}
static void dispatch(Engine *s) {
    if(s->failed||s->action!=IDLE)return;
    if(s->qhead<s->qtail) {
        Event *e=&s->events[s->queue[s->qhead++]];
        s->action_id=e->id;
        s->event_kind=e->kind;
        schedule(s,DISPATCH,s->ops->dpdrf?3:4);
    }
    else if(s->ops->dispatch_idle) s->ops->dispatch_idle(s);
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
        REQUIRE(s->ops->full_complete,"unexpected full-allocation completion");
        s->ops->full_complete(s);
    }
    else if(action==RESET) {
        REQUIRE(s->ops->reset_complete,"unexpected reset completion");
        s->ops->reset_complete(s);
    }
    else if(action==STEP) {
        REQUIRE(s->ops->step_complete,"unexpected DRF step completion");
        s->ops->step_complete(s);
    }
    else if(action==DISPATCH) {
        if(s->event_kind=='D') {
            if(s->ops->departure)s->ops->departure(s,s->action_id);
        }
        else if(u->live&&s->ops->arrival)s->ops->arrival(s,s->action_id);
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
    if(!strcmp(policy,"nrdrf"))s->ops=&nrdrf_scheduler;
    else if(!strcmp(policy,"rdrf"))s->ops=&rdrf_scheduler;
    else if(!strcmp(policy,"dpdrf"))s->ops=&dpdrf_scheduler;
    else if(!strcmp(policy,"plain"))s->ops=&plain_dpdrf_scheduler;
    REQUIRE(s->ops,"invalid policy");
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
