#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include "split_ticks.h"

#define CHECK(x) do { if (!(x)) { fprintf(stderr,"failed check %d\n",__LINE__);return 1; } } while(0)

/* Independent reference form, with an explicit minimum. */
static uint32_t reference(uint32_t i) {
    if (i<1153926) return 0;
    uint32_t c=(3*i+7403043)/2;
    uint32_t b=i+4451542;
    uint32_t low=b<c?b:c;
    return low<6398899?low:6398899;
}

static double unit(double t) { return t>0.0 ? -expm1(-5.0*t) : 0; }
static double reading(double t, double s) {
    return s*(unit(t)-unit(t-.35))+(2-2*s)*(unit(t-.0875)-unit(t-.2625));
}

int main(void) {
    CHECK(split_threshold(4194304u)==UINT32_MAX);
    CHECK(split_threshold(UINT32_MAX)==UINT32_MAX);
    CHECK(split_decide(UINT32_MAX,0)==SPLIT_INVALID);
    CHECK(split_decide(0,8388608)==SPLIT_INVALID);
    CHECK(split_decide(split_threshold(1153926),5432411)==SPLIT_M);
    CHECK(split_decide(split_threshold(1153926),5432409)==SPLIT_E);
    CHECK(split_decide(split_threshold(1153926),5432410)==SPLIT_M);
    CHECK(nearbyint(4194304.0*(reading(.1438844-.078836241,.8)+.053))==1153926.0);
    CHECK(nearbyint(8388608.0*(reading(2*.1438844-.078836241,.8)-.053))==5432410.0);
    CHECK(split_restore(split_hold(4194304u))==UINT32_MAX);
    CHECK(split_restore(793433u)==UINT32_MAX);
    unsigned distinct=0;
    uint32_t last=UINT32_MAX;
    for (uint32_t i=0;i<4194304u;i++) {
        uint32_t t=split_threshold(i);
        CHECK(t==reference(i));
        CHECK(split_restore(split_hold(i))==t);
        if (i) CHECK(t>=last);
        if (t!=last) distinct++;
        CHECK(split_hold(i)==distinct-1);
        last=t;
        CHECK(t<8388608u && split_decide(t,t)==SPLIT_M);
        if(t) CHECK(split_decide(t,t-1)==SPLIT_E);
    }
    CHECK(distinct==793433u);
    CHECK(524288u<distinct && distinct<1048576u);
    printf("PASS: %u distinct thresholds, 20-bit hold/restore equivalent for every first code.\n",distinct);
    unsigned tests=0;
    for (int x=0;x<=8;x++) for (int d=0;d<=80;d++) for (int shape=0;shape<2;shape++){
        double period=.1438844+.0000042*x/8, delay=.001*d, s=shape?.8:1.2;
        double first=reading(period-delay,s),second=reading(2*period-delay,s);
        for (int sign=-1;sign<=1;sign++) for(int other=-1;other<=1;other++){
            uint32_t i=(uint32_t)nearbyint(4194304.0*(first+.053*sign));
            uint32_t j=(uint32_t)nearbyint(8388608.0*(second+.053*other));
            CHECK(split_decide(split_threshold(i),j)==(shape?SPLIT_M:SPLIT_E));
            tests++;
        }
    }
    printf("PASS: 4194304 threshold inputs, boundary decisions, 4 invalid inputs, reversed-pair controls and %u synthetic cases.\n",tests);
    return 0;
}
