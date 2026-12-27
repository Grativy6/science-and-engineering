// Exercise the real private 420-edge replay and both sides of its last address.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace peach;
constexpr bool slim=SIZE_BITS==32;
struct Interval{U start=0,end=0;};
struct Bench{
    Vfirst_light d;
    U clock=0,entered=0,captured=0,steps=0;
    void tick(bool public_edge=false){
        d.clk=0;d.eval();
        if(d.stage==7){
            steps++;
            if(!entered)entered=clock+1;
        }
        if(d.match_here)captured=clock+1;
        need(!d.write_enable,"unrequested write");
        d.clk=1;d.eval();clock++;
        if(!public_edge)need(!d.visible&&!d.word&&!d.held,"stray strobe");
    }
    void reset(U id){
        d.saved=id;d.offer=0;d.reset_n=d.request=d.confirm=d.stop=0;
        d.source_bound=d.source_quiet=0;
        d.bound=d.write_done=d.allow_capacity=d.allow_move=1;
        d.code=d.owner_code=15;d.permit=63;tick();
        d.reset_n=1;clock=entered=captured=steps=0;
    }
    void trial(const char* label,U id,bool good,int glitch=-1){
        reset(id);
        while(!d.failed&&!d.armed){
            if(d.stage==7 && int(steps)==glitch)d.saved=id+1;else d.saved=id;
            tick();need(clock<1000000,"deadline");
        }
        need(steps==420 && captured && bool(d.armed)==good && bool(d.failed)!=good,"replay state");
        U at=clock;
        if(good){
            auto ref=slim?decode32(id):decode(id);
            need(ref.k==d.private_capacity && ref.stock()==d.private_count,"owner");
            for(int q=0;q<7;q++){
                for(int t=0;t<=8;t++){
                    d.request=t==0;d.code=d.owner_code=q;d.confirm=t==1;
                    tick(t==8);
                }
                need(d.visible && (d.held?HOLD:int(d.word))==ref.ask(q),"public reply");
                tick();
            }
        }else{
            need(!d.private_capacity && !d.private_count,"invalid owner");
            for(int t=0;t<12;t++){d.code=d.owner_code=0;d.request=t==0;d.confirm=t==1;tick();}
        }
        std::cout<<"{\"test\":\""<<label<<"\",\"id\":"<<id<<",\"live\":"<<good
                 <<",\"decision\":"<<at<<",\"match\":"<<captured<<",\"first_replay\":"<<entered<<"}";
    }
};
int main(){
    Interval full,second,spare,hole,tail;
    U cursor=1;
    auto check=[&](const Spec& s,int n,int stride){
        U end=cursor+U(n)*stride;
        if(s.kind==Aligned && s.x==127 && s.t==10){
            if(!full.start)full.start=cursor;
            full.end=end;
            if(s.y==418)second={cursor,end};
            if(s.y==419)tail={cursor,end};
        }
        if(s.kind==Spare && s.p==1 && s.x==14 && s.w==14 && s.y==7)spare={cursor,end};
        if(s.kind==Mass && s.x==3 && s.y==0)hole={cursor,end};
        cursor=end;
    };
    if(slim)corpus_blocks([&](const Spec& s,int n,int span,const Profile&){check(s,n,span);});
    else blocks(check);
    need(full.end-full.start==U(7*420*(slim?199:256)) && spare.start && tail.end==full.end,
         "old anchor boundaries");
    Profile source;
    for(int k=1;k<=7;k++){int n=10*k-418%k;source.set(k,n,n);}
    U enrolled=slim?enroll32(source,65,7):enroll(source,65,7);
    need(enrolled>=second.start && enrolled<second.end,"independent enrollment");
    U last=tail.start+6*(slim?202:256)+201;
    Bench bench;
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"first\":"<<full.start<<",\"past_end\":"<<full.end
             <<",\"enrolled\":"<<enrolled<<",\"trials\":[";
    bench.trial("first",full.start,true);std::cout<<",";
    bench.trial("enrolled-418",enrolled,true);std::cout<<",";
    bench.trial("final-419",last,true);std::cout<<",";
    bench.trial("neighbor",last+1,slim);std::cout<<",";
    bench.trial("spare-7",spare.start,true);std::cout<<",";
    bench.trial("changed-during-replay",last,false,418);
    if(!slim){
        need(hole.start,"old mass reservation");
        std::cout<<",";bench.trial("reserved-mass",hole.start,false);
        std::cout<<",";bench.trial("next-group",full.end,true);
    }
    std::cout<<"]}\n";
}
