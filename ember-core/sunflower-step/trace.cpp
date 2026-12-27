// All observed phase inputs and the old ordered address intervals.
#include "Vphase_probe.h"
#include <iostream>
#include <array>
#include <vector>
#include <stdexcept>
#include <cstdint>
using U=uint64_t;
Vphase_probe d;
void need(bool ok){if(!ok)throw std::runtime_error("bad public schedule");}
void edge(){d.clk=1;d.eval();d.clk=0;d.eval();}
void reset(){
    d.clk=0;d.run=1;d.reset_n=0;d.eval();edge();
    d.reset_n=1;d.eval();need(!d.emit && !d.finished && d.state_id==0);
}
using Entry=std::array<U,12>;
Entry snap(){return {d.state_id,d.width,d.mask,d.f,d.checking,d.live,d.quick,d.leaving,d.landing,d.limit,d.emit,d.length};}
int main(){
    reset();
    std::vector<Entry> golden;
    std::array<unsigned,6> gaps{},at{};
    unsigned maxgap=0,handovers=0;
    while(!d.finished){
        need(golden.size()<200000);
        if(d.leaving){
            unsigned s=d.state_id==0?0:d.f+1;
            need(d.landing>=s&&d.landing<=d.limit);
            const unsigned gap=d.landing-s;
            if(gap){
                ++handovers;
                unsigned kind=(d.state_id==0?0:d.checking?(d.live?1:2):3);
                if(d.landing==d.limit)kind=4;
                if(gap>gaps[kind]){gaps[kind]=gap;at[kind]=golden.size();}
                if(gap>maxgap){maxgap=gap;at[5]=golden.size();gaps[5]=gap;}
            }
        }
        if(d.checking)std::cout<<"P "<<unsigned(d.width)<<" "<<unsigned(d.mask)<<" "<<d.f<<" "<<unsigned(d.live)<<" "<<unsigned(d.quick)<<" "<<golden.size()+1<<"\n";
        if(d.emit)std::cout<<"E "<<golden.size()+1<<" "<<d.length<<"\n";
        golden.push_back(snap());edge();
    }
    // For the largest example of each kind, replace the edge that would
    // jump or the very next edge with reset. Replay all observable wires.
    std::vector<unsigned> done;
    for(unsigned i=0;i<at.size();++i)if(gaps[i]){
        for(unsigned side:{0u,1u}){
            const unsigned cut=at[i]+side;
            bool duplicate=false;
            for(auto seen:done)if(cut==seen)duplicate=true;
            if(duplicate || cut>=golden.size())continue;
            done.push_back(cut);
            reset();
            for(unsigned t=0;t<cut;++t)edge();
            need(snap()==golden[cut]);
            reset();
            for(const auto& x:golden){need(!d.finished && snap()==x);edge();}
            need(d.finished&&!d.emit);
            std::cout<<"R "<<i<<" "<<cut+1<<" "<<gaps[i]<<" "<<side<<"\n";
        }
    }
    std::cout<<"T "<<golden.size()<<" "<<handovers<<" "<<maxgap<<"\n";
}
