/* Shared two-resource event engine. Policy implementations live in the
 * scheduler-specific source files. Input/output contract: README.md. */
#include <limits.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "scheduler_internal.h"

static void touch(User *u,double t) {
    double dt=t-u->last;
    u->integral+=dt*(double)u->tasks;
    if(!u->tasks)u->zero+=dt;
    u->last=t;
}

static void advance(Engine *s,double t) {
    double dt=t-s->now;
    for(int r=0;r<2;r++)s->area[r]+=dt*(double)s->used[r]/s->cap[r];
    if(s->action!=IDLE)s->busy+=dt;
    s->now=t;
}

bool fits(Engine *s,User *u,unsigned long count) {
    for(int r=0;r<2;r++)if(u->d[r]&&count>(s->cap[r]-s->used[r])/u->d[r])return false;
    return true;
}

void change(Engine *s,size_t id,unsigned long count) {
    User *u=&s->u[id];
    touch(u,s->now);
    if(count>u->tasks) {
        unsigned long delta=count-u->tasks;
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

/* Compare non-negative fractions without cross-product overflow. */
static int fraction_compare(unsigned long an,unsigned long ad,
                              unsigned long bn,unsigned long bd) {
    int direction=1;
    for(;;) {
        unsigned long aq=an/ad,bq=bn/bd;
        if(aq!=bq)return direction*((aq>bq)-(aq<bq));
        unsigned long ar=an%ad,br=bn%bd;
        if(!ar||!br)return direction*((ar>0)-(br>0));
        an=ad;
        ad=ar;
        bn=bd;
        bd=br;
        direction=-direction;
    }
}

/* Exact dominant-share ordering keeps equal shares tied by user ID. */
int compare(Engine *s,size_t a,size_t b,bool candidate) {
    User *x=&s->u[a],*y=&s->u[b];
    int xr=fraction_compare(x->d[0],s->cap[0],x->d[1],s->cap[1])>=0?0:1;
    int yr=fraction_compare(y->d[0],s->cap[0],y->d[1],s->cap[1])>=0?0:1;
    unsigned long xt=candidate?x->candidate:x->tasks;
    unsigned long yt=candidate?y->candidate:y->tasks;
    /* Feasible allocations keep each product at or below its capacity. */
    int c=fraction_compare(xt*x->d[xr],s->cap[xr],yt*y->d[yr],s->cap[yr]);
    return c?c:(a>b)-(a<b);
}

void push(Engine *s,size_t id) {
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
    100*(1-(double)s->used[0]/s->cap[0]),100*(1-(double)s->used[1]/s->cap[1]));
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

static double complexity(size_t n,int key) {
    double logn=log2((double)n+1);

    if(key==0)return (double)n*logn;
    if(key==1||key==4)return logn;
    if(key==2)return (double)n;
    return 0;
}


static double cost(Engine *s,int key) {
    size_t n=s->pooln?s->pooln:1;

    if(key==3) {
        double total=0;
        for(size_t j=0;j<s->nc;j++)total+=s->cost[j].value[key];
        return total/(double)s->nc;
    }

    if(s->nc==1)return s->cost[0].value[key];

    size_t right=1;
    while(right<s->nc&&n>s->cost[right].n)right++;
    if(right==s->nc)right=s->nc-1;

    Cost *a=&s->cost[right-1];
    Cost *b=&s->cost[right];
    double x=complexity(n,key);
    double x0=complexity(a->n,key);
    double x1=complexity(b->n,key);
    double f=(x-x0)/(x1-x0);
    double value=a->value[key]+f*(b->value[key]-a->value[key]);

    return value>0?value:0;
}

void schedule(Engine *s,Action action,int key) {
    s->action=action;
    s->done=s->now+cost(s,key);
}

void set_weight(Engine *s,User *u) {
    long double d0=(long double)u->d[0]/(long double)s->cap[0];
    long double d1=(long double)u->d[1]/(long double)s->cap[1];
    u->weight=fmaxl(d0,d1);
}

void pool_add(Engine *s,size_t id) {
    User *u=&s->u[id];
    u->position=s->pooln;
    s->active[s->pooln++]=id;
}

void pool_remove(Engine *s,size_t id) {
    User *u=&s->u[id];
    if(u->position==SIZE_MAX)return;
    size_t moved=s->active[--s->pooln];
    s->active[u->position]=moved;
    s->u[moved].position=u->position;
    u->position=SIZE_MAX;
}

static void dispatch(Engine *s) {
    if(s->failed||s->action!=IDLE)return;
    if(s->dispatched<s->index) {
        Event *e=&s->events[s->dispatched++];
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
        u->live=true;
        u->arrival=u->last=s->now;
    }
    else {
        touch(u,s->now);
        u->live=false;
        for(int r=0;r<2;r++) {
            s->used[r]-=u->tasks*u->d[r];
        }
        s->departure_stops+=u->tasks;
        pool_remove(s,e->id);
        s->wake=true;
    }
    s->index++;
    size_t pending=s->index-s->dispatched;
    if(pending>s->max_queue)s->max_queue=pending;
}

static void complete(Engine *s) {
    advance(s,s->done);
    Action action=s->action;
    s->action=IDLE;
    s->done=INFINITY;
    User *u=&s->u[s->action_id];
    if(action==FULL) {
        s->ops->full_complete(s);
    }
    else if(action==RESET) {
        s->ops->reset_complete(s);
    }
    else if(action==STEP) {
        s->ops->step_complete(s);
    }
    else if(action==DISPATCH) {
        if(s->event_kind=='D') {
            if(s->ops->departure)s->ops->departure(s,s->action_id);
        }
        else if(u->live&&s->ops->arrival)s->ops->arrival(s,s->action_id);
    }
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
    scanf("%lu %lu",&s->cap[0],&s->cap[1]);
    long double numerator,denominator;
    scanf("%Lf/%Lf",&numerator,&denominator);
    s->reserve=numerator/denominator;
    scanf("%lf %zu",&s->horizon,&s->nc);
    s->cost=calloc(s->nc?s->nc:1,sizeof(*s->cost));
    for(size_t j=0;j<s->nc;j++) {
        Cost *c=&s->cost[j];
        scanf("%zu",&c->n);
        for(int k=0;k<5;k++)scanf("%lf",&c->value[k]);
    }
    scanf("%zu %zu",&s->ninitial,&s->ne);
    s->n=s->ninitial+s->ne;
    s->u=calloc(s->n?s->n:1,sizeof(*s->u));
    s->events=calloc(s->ne?s->ne:1,sizeof(*s->events));
    if(!s->ops->dpdrf)s->heap=calloc(s->n?s->n:1,sizeof(size_t));
    s->work_ids=calloc(s->n?s->n:1,sizeof(size_t));
    s->active=calloc(s->n?s->n:1,sizeof(size_t));
    for(size_t j=0;j<s->n;j++) {
        s->u[j].first=NAN;
        s->u[j].arrival=NAN;
        s->u[j].position=SIZE_MAX;
    }
    for(size_t j=0;j<s->ninitial;j++) {
        User *u=&s->u[j];
        scanf("%lu %lu",&u->d[0],&u->d[1]);
        u->live=true;
        u->arrival=u->last=0.0;
    }
    for(size_t j=0;j<s->ne;j++) {
        Event *e=&s->events[j];
        unsigned long d[2];
        scanf("%lf %c %zu %lu %lu",&e->time,&e->kind,&e->id,&d[0],&d[1]);
        if(e->kind=='A') {
            s->u[e->id].d[0]=d[0];
            s->u[e->id].d[1]=d[1];
        }
    }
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
        if(isnan(u->arrival))continue;
        if(u->live) {
            touch(u,s->now);
        }
        double ds=fmax((double)u->d[0]/s->cap[0],(double)u->d[1]/s->cap[1]);
        printf("{\"type\":\"user\",\"user_id\":%zu,\"integrated_tasks\":%.17g,\"integrated_share\":%.17g,\"zero_service_duration\":%.17g,\"terminal_tasks\":%lu,\"completed\":%d,\"arrival\":%.17g,\"end\":%.17g,\"waiting_to_first\":",j,u->integral,u->integral*ds,u->zero,u->tasks,!u->live,u->arrival,u->last);
        if(isnan(u->first))printf("null");
        else printf("%.17g",u->first-u->arrival);
        printf(",\"d_1\":%lu,\"d_2\":%lu,\"ds\":%.17g,\"initial\":%d,\"never_served\":%d,\"observed_duration\":%.17g,\"terminal_share\":%.17g,\"average_share\":",u->d[0],u->d[1],ds,j<s->ninitial,isnan(u->first),u->last-u->arrival,u->tasks*ds);
        if(u->last>u->arrival)printf("%.17g",u->integral*ds/(u->last-u->arrival));
        else printf("null");
        puts("}");
    }
}

static void cleanup(Engine *s) {
    free(s->u);
    free(s->heap);
    free(s->work_ids);
    free(s->active);
    free(s->events);
    free(s->cost);
}

int scheduler_main(const SchedulerOps *ops,int argc) {
    Engine s= {
        0
    }
    ;
    s.ops=ops;
    s.verbose=argc>1;
    read_input(&s);
    s.ops->start_full(&s,false);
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

