// Synthetic reset from every address in the first general reservation.
#include "Vfirst_light.h"
#include <iostream>
#include <stdexcept>
#include <cstdint>
using U=uint64_t;
Vfirst_light d;
void need(bool cond,const char* why){if(!cond)throw std::runtime_error(why);}
void tick(){
    d.clk=0;d.eval();
    need(!d.write_enable,"unexpected write");
    d.clk=1;d.eval();
    need(!d.armed && !d.visible && !d.held && !d.word && !d.private_capacity &&
         !d.private_count && !d.write_enable && !d.decoded,"unexpected exposure");
}
int main(){
    U first,past;
    std::cin>>first>>past;
    need(first>0 && (past-first==4608||past-first==3328||past-first==3840),"gap");
    d.offer=0;d.stop=0;d.bound=1;d.write_done=1;
    d.allow_capacity=d.allow_move=1;d.permit=63;d.source_bound=d.source_quiet=0;
    U count=0;
    for(U i=first;i<past;i++){
        d.saved=i;d.reset_n=0;d.request=d.confirm=0;d.code=d.owner_code=15;tick();
        d.reset_n=1;
        for(int t=1;t<=1945;t++){
            tick();need(d.failed==(t==1945),"different refusal edge");
        }
        d.code=d.owner_code=2;
        for(int t=0;t<12;t++){d.request=t==0;d.confirm=t==1;tick();need(d.failed,"fault cleared");}
        count++;
        if(count%512==0)std::cerr<<"checked "<<count<<"\n";
    }
    std::cout<<"{\"first\":"<<first<<",\"past\":"<<past<<",\"count\":"<<count
             <<",\"failed_tick\":1945,\"strobes\":0,\"writes\":0}\n";
}
