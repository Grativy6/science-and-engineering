// Test-only shortened budget. The timing case uses a real early upper
// match, even when the address cursor has reached its expected limit.
#include "Vfirst_light.h"
#include <iostream>
#include <stdexcept>
#include <cstdint>
using U=uint64_t;
void need(bool ok){if(!ok)throw std::runtime_error("short deadline test");}
int main(){
    U lower,upper,ready;
    std::cin>>lower>>upper>>ready;
    Vfirst_light d;
    bool final_count=false;
    for(int side=0;side<2;side++){
        d.saved=side?upper:lower;d.offer=0;d.reset_n=0;
        d.request=d.confirm=d.stop=d.source_quiet=d.source_bound=0;
        d.allow_move=d.allow_capacity=d.bound=d.write_done=1;
        d.code=d.owner_code=15;d.permit=63;
        d.clk=0;d.eval();d.clk=1;d.eval();d.reset_n=1;
        bool seen=false,deadline=false;
        U edge=0;
        while(!d.failed&&!d.armed){
            d.clk=0;d.eval();
            if(d.match_here)seen=true;
            if(d.finished&&d.stage==1){
                need(d.drain_probe==!side);
                deadline=true;
                if(side)final_count=d.count_probe;
            }
            need(!d.write_enable);
            d.clk=1;d.eval();edge++;
            need(edge<=ready && !d.visible && !d.word && !d.held);
        }
        need(seen && deadline);
        if(!side)need(d.armed && edge==ready-1);
        else{
            need(d.failed&&!d.armed&&!d.private_count&&!d.private_capacity && edge==ready-2);
            d.code=d.owner_code=2;
            for(int i=0;i<12;i++){
                d.request=i==0;d.confirm=i==1;
                d.clk=0;d.eval();d.clk=1;d.eval();
                need(!d.visible&&!d.held&&!d.word&&!d.write_enable);
            }
        }
    }
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"lower_ready\":"<<ready-1
             <<",\"upper_refused\":"<<ready-2<<",\"upper_final_count\":"<<(final_count?"true":"false")
             <<",\"upper_drain\":false,\"upper_strobes\":0}\n";
}
