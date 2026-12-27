// Probe reserved and usable positions in the largest general-format bundle.
// Identify original addresses with the published allocator, independently
// of the new hardware grouping.
#include "corpus.hpp"
#include "Vfirst_light.h"
#include <iostream>
#include <vector>
using namespace peach;
struct Example{U key;bool live;};
struct Bench{
    Vfirst_light d;
    U time=0,match=0;
    void tick(bool allow=false){
        d.clk=0;d.eval();
        if(d.match_here)match=time+1;
        need(!d.write_enable,"unexpected update");
        d.clk=1;d.eval();time++;
        need(allow || (!d.visible&&!d.word&&!d.held),"early public data");
    }
    void trial(Example sample){
        time=match=0;
        d.reset_n=d.stop=d.confirm=d.request=d.source_bound=0;
        d.bound=d.allow_move=d.allow_capacity=d.source_quiet=d.write_done=1;
        d.saved=sample.key;d.offer=0;d.code=d.owner_code=15;d.permit=63;
        tick();time=0;d.reset_n=1;
        while(!d.failed&&!d.armed){tick();need(time<5000000,"no result");}
        U decision=time;
        need(bool(d.armed)==sample.live && bool(d.failed)!=sample.live,"slot disposition");
        if(sample.live){
            auto owner=decode(sample.key);
            need(d.private_count==owner.stock() && d.private_capacity==owner.k,"owner");
            for(int job=0;job<7;job++){
                for(int i=0;i<9;i++){
                    d.request=i==0;d.confirm=i==1;d.code=d.owner_code=job;
                    tick(i==8);
                }
                need(d.visible && (d.held?HOLD:int(d.word))==owner.ask(job),"logical reply");
                tick();
            }
        }else{
            need(!d.private_count && !d.private_capacity,"reserved owner");
            for(int i=0;i<12;i++){d.request=i==0;d.confirm=i==1;d.code=d.owner_code=2;tick();}
        }
        std::cout<<"{\"id\":"<<sample.key<<",\"match\":"<<match<<",\"live\":"<<sample.live
                 <<",\"tick\":"<<decision<<"}";
    }
};
int main(){
    U start=1,first=0,total=0;
    blocks([&](const Spec& s,int n,int span){
        if(s.kind==Wide && s.p==6 && s.q==7 && s.r==0 && !s.b[0]){
            if(!first)first=start;
            need(n==13 && span==256 && start==first+total*3328,"bundle bounds");
            ++total;
        }
        start+=U(n)*span;
    });
    need(total==1554 && first,"largest group");
    Profile p;p.set(6,7,12);p.set(7,8,14);p.same=false;
    U known=enroll(p,7,6);
    need(known==first+3328+5*256+7,"enrolled witness");
    std::vector<Example> cases={
        {first,false},                         // t=1 is too narrow
        {first+3328,true},                     // first place of the next interval
        {known,true},                          // genuinely enrolled issuer inventory
        {first+3328+248,true},                 // highest legal base at width 7
        {first+3328+249,false},                // next base overflows
        {first+36*3328,false},                 // t=37, high endpoint 259
        {first+(total-1)*3328+12*256+224,true}, // final descriptor, final owner, final base
        {first+total*3328-1,false}             // last reserved byte position
    };
    Bench b;
    std::cout<<"{\"start\":"<<first<<",\"blocks\":"<<total<<",\"positions\":"<<total*3328
        <<",\"witness\":"<<known<<",\"trials\":[";
    bool sep=false;
    for(auto example:cases){
        if(sep)std::cout<<",";
        sep=true;
        b.trial(example);
    }
    std::cout<<"]}\n";
}
