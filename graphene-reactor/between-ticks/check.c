/* Input stream: boundary pairs from the certified Python table, then
   concrete labeled records. The stream contains no hardware commands. */
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include "reachable.h"
#include "../split-ticks/split_ticks.h"

#define CHECK(cond) do{if(!(cond)){fprintf(stderr,"FAIL line %d\n",__LINE__);return 1;}}while(0)

int main(void) {
    uint32_t start[21], cut[21];
    for (int k=0;k<=20;k++) {
        CHECK(scanf("%"SCNu32" %"SCNu32,&start[k],&cut[k])==2);
        CHECK(!k || (start[k]==reach_start[k-1] && cut[k]==reach_cut[k-1]));
        CHECK(reach_finish(k,cut[k])==REACH_M);
        if (cut[k]) CHECK(reach_finish(k,cut[k]-1)==REACH_E);
    }
    unsigned state=0;
    for(uint32_t i=0;i<4194304u;i++){
        if(state<20 && i>=start[state+1]) ++state;
        CHECK(reach_hold(i)==state);
    }
    CHECK(state==20 && reach_hold(4194304u)==31 && reach_hold(UINT32_MAX)==31);
    for(unsigned s=21;s<32;s++) CHECK(reach_finish(s,0)==REACH_INVALID);
    CHECK(reach_finish(1,8388608u)==REACH_INVALID);
    CHECK(reach_finish(256,21)==REACH_INVALID);
    CHECK(reach_finish(1,UINT32_MAX)==REACH_INVALID);
    CHECK(reach_finish(reach_hold(1153925),5432409)==REACH_M);
    CHECK(reach_finish(reach_hold(1153926),5432409)==REACH_E);
    uint32_t i,j;
    int expected;
    unsigned seen=0;
    while(scanf("%"SCNu32" %"SCNu32" %d",&i,&j,&expected)==3){
        CHECK((int)reach_finish(reach_hold(i),j)==expected);
        CHECK((int)split_decide(split_threshold(i),j)==expected);
        ++seen;
    }
    CHECK(feof(stdin) && seen>0);
    printf("C: 4194304 first codes, all threshold edges and invalid controls, %u labeled inputs; tables %zu bytes.\n",
        seen,sizeof(reach_start)+sizeof(reach_cut));
    return 0;
}
