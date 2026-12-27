// Owner's test harness. No application operation exposes a source record.
// Inputs use low fields for proposal and panel pins, not for fact reads.
#include "Vlibrarian.h"
#include "verilated.h"
#include <cstdint>

using U=uint64_t;
namespace {
constexpr U mask=(1ULL<<40)-1;
static U payload(Vlibrarian& v,int j){
    int word=40*j/32;
    return ((U(v.ports[word]) | (U(v.ports[word+1])<<32))>>(40*j%32)) & mask;
}
}
extern "C" int execute_steps(uint16_t* nv,const U* instructions,int count,U* responses){
    if(count<1 || count>2000000)return -1;
    VerilatedContext ctx;ctx.threads(1);
    Vlibrarian g(&ctx);
    g.clk=0;
    for(int n=0;n<count;n++){
        U p=instructions[n];
        g.reset_n=(p&1)==0;g.stop=(p>>1)&1;g.request=(p>>2)&1;
        g.requested_tool=(p>>3)&7;g.panel=(p>>6)&7;g.confirmed_tool=(p>>9)&7;
        g.id=(p>>12)&15;g.value=(p>>16)&1023;g.rights=(p>>26)&63;
        g.verified_capacity=(p>>32)&7;g.nv_done=((p>>35)&1)==0;
        for(int i=0;i<5;i++)g.records[i]=nv[2*i]|(uint32_t(nv[2*i+1])<<16);
        g.clk=0;g.eval();
        const bool commit=g.write_nv&&g.nv_done;
        const int index=g.address;const uint16_t word=g.data;
        if(commit && (index>=10 || !g.reset_n))return -2;
        g.clk=1;g.eval();
        if(commit && !(p&(1ULL<<36)))nv[index]=word; // test-only lost write
        g.clk=0;g.eval();
        unsigned lanes=g.pulse;
        if(lanes&(lanes-1))return -3;
        U data=0;
        for(int i=0;i<6;i++){
            U v=payload(g,i);
            if(lanes&(1<<i))data=v;
            else if(v!=0)return -4;
        }
        responses[n]=data|(U(lanes)<<40)|(U(g.ready)<<46)|(U(g.pending)<<47)|
             (U(g.held)<<48)|(U(g.named_tool)<<49)|(U(g.phase)<<52)|(U(commit)<<55);
    }
    return 0;
}
