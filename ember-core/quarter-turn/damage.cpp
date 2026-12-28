// Test build only. Corrupt a single bit on the guide read at launch.
#include "Vfirst_light.h"
#include <cstdint>
#include <iostream>
#include <stdexcept>
using U=uint64_t;
Vfirst_light d;
void need(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
// Q lags I by 1/4 period. Each call generates just one edge.
// Input is a zero-based event number within a primary period.
void fire(int e){
#if EVENTS == 4
    if(e==0)d.clk=1;
    else if(e==1)d.quad=1;
    else if(e==2)d.clk=0;
    else d.quad=0;
#else
    d.clk=e==0;
#endif
    d.eval();
}
void tick(){
    d.eval();
    need(!d.write_enable,"write");
    for(int j=0;j<EVENTS;j++){
        fire(j);
        need(!d.write_enable,"write after edge");
    }
}
int main(){
    int ready;std::cin>>ready;
    int good=0,bad=0;
    d.offer=d.source_bound=d.source_quiet=d.stop=0;
    d.bound=d.write_done=d.allow_capacity=d.allow_move=1;d.permit=63;
    for(int door=0;door<16;door++){
        U word;std::cin>>word;need(bool(std::cin),"missing key");
        for(int bit=-1;bit<=96;bit++){
            bool fault=bit>=0 && bit<96;
            d.saved=word;d.code=d.owner_code=15;d.request=d.confirm=d.reset_n=0;
            for(int i=0;i<3;i++)d.damage[i]=fault && i==bit/32 ? 1u<<(bit%32):0;
            tick();d.reset_n=1;
            for(int t=1;t<=ready;t++){
                tick();
                need(!d.visible&&!d.held&&!d.word,"visible");
                need(d.failed==(fault && t>=ready-1),"refusal edge");
                need(d.armed==(!fault && t==ready),"wrong arm");
                if(fault)need(!d.private_capacity&&!d.private_count&&!d.decoded,"owner");
                if(t==1)need(bool(d.syndrome)==fault,"check bits");
            }
            d.code=d.owner_code=0;
            for(int t=0;t<12;t++){
                d.request=t==0;d.confirm=t==1;tick();
                need(d.visible==(!fault && t==8),"grant");
                if(fault)need(d.failed&&!d.word&&!d.held,"stale output");
            }
            if(fault)bad++;else good++;
        }
    }
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"clean\":"<<good<<",\"rejected\":"<<bad
             <<",\"refusal\":"<<ready-1<<",\"wrong_releases\":0}\n";
}
