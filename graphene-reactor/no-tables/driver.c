/* Test-only input arrays contain expected values from the separate Python
   formulas. No test data or arrays are compiled into the decoder object. */
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include <stdlib.h>
extern uint8_t save_input(uint32_t i);
extern int classify(uint32_t state,uint32_t j);
#define CK(expr) do {if(!(expr)){fprintf(stderr,"check failed, line %d\n",__LINE__); return 1;}} while(0)

int main(void) {
    unsigned states;
    uint32_t starts[31], cuts[31], i, j;
    CK(scanf("%u",&states)==1 && (states==21 || states==31));
    for (unsigned s=0; s<states;s++) {
        CK(scanf("%"SCNu32" %"SCNu32,&starts[s],&cuts[s])==2);
        CK(save_input(starts[s])==s);
        CK(classify(s,cuts[s])==1);
        if (cuts[s]) CK(classify(s,cuts[s]-1)==0);
        CK(classify(s,0)==(cuts[s]==0));
        CK(classify(s,8388607u)==1);
    }
    unsigned s=0;
    for(i=0; i<4194304u; ++i){
        if(s+1<states && i>=starts[s+1]) ++s;
        CK(save_input(i)==s);
    }
    CK(s+1==states && save_input(i)==31 && save_input(UINT32_MAX)==31);
    for(s=states;s<=31;s++) CK(classify(s,0)==-1);
    CK(classify(1,8388608)==-1 && classify(0,UINT32_MAX)==-1 && classify(UINT32_MAX,2)==-1);
    int expected;
    unsigned n=0;
    while (scanf("%"SCNu32" %"SCNu32" %d",&i,&j,&expected)==3) {
        CK(classify(save_input(i),j)==expected);
        ++n;
    }
    CK(feof(stdin) && n==14028);
    printf("  PASS %u states: every first code, cutoff edges, invalid inputs and %u records\n",states,n);
    return 0;
}
