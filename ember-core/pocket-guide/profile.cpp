#include "Vwalk.h"
#include <cstdint>
#include <iostream>
#include <stdexcept>
using U=uint64_t;
int main(){
    Vwalk d;
    d.seek=0;
    auto tick=[&](){d.clk=1;d.eval();d.clk=0;d.eval();};
    for(int i=0;i<16;i++){
        d.route=i;d.reset_n=d.start=0;tick();d.reset_n=d.start=1;tick();d.start=0;
        unsigned clock=0;U mass=0;
        while(!d.finished){
            if(!d.drained){
                if(d.marker)std::cout<<i<<" "<<clock<<" "<<d.marker<<" "<<mass<<"\n";
                if(d.emit)mass+=d.amount;
                ++clock;
            }
            tick();
        }
        if(!d.drained)throw std::runtime_error("not drained");
        std::cout<<i<<" "<<clock<<" 0 "<<mass<<"\n";
    }
}
