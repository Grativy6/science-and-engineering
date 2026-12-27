// Only this harness can shorten the replay deadline. The build used for
// timing always gets the full 729 or 786 ticks, even after a private hit.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
using namespace peach;
constexpr bool slim=SIZE_BITS==32;
U first(int f){
    Profile p;
    // Capacity one pins the first common tray count to these stocks.
    // With {2,3,7} the second example normalizes to phase 17 instead.
    for(int k:{1,3,7}){int n=k-f%k;p.set(k,n,n);}
    int n=7-f%7;
    U id=slim?enroll32(p,n,7):enroll(p,n,7);
    auto ref=slim?decode32(id):decode(id);
    need(ref.s.kind==Aligned && ref.s.y==f && ref.k==7 && ref.stock()==n &&
         ref.ask(2)==1 && ref.ask(0)==HOLD,"enrollment");
    return id;
}
struct Bench{
    Vfirst_light d;
    int clock=0,count=0,hit=0;
    void tick(bool reply=false){
        d.clk=0;d.eval();
        if(d.reset_n && d.stage==7){
            ++count;
            if(d.hit_probe){need(!hit,"second hit");hit=count;}
        }
        need(!d.write_enable,"write");
        d.clk=1;d.eval();++clock;
        need(clock<4096 && d.visible==reply,"timing");
        if(!reply)need(!d.word&&!d.held,"payload");
    }
    void trial(U id,int depth,int budget,bool simple){
        d.test_stop=budget-1;
        d.saved=id;d.offer=0;d.reset_n=d.request=d.confirm=d.stop=0;
        d.source_bound=d.source_quiet=0;
        d.bound=d.write_done=d.allow_capacity=d.allow_move=1;
        d.code=d.owner_code=15;d.permit=63;
        clock=count=hit=0;tick();clock=0;d.reset_n=1;
        while(!d.failed&&!d.armed)tick();
        int at=clock;
        bool live=depth<=budget;
        need(count==budget && hit==(live?depth:0),"private phase");
        need(live==bool(d.armed) && live!=bool(d.failed),"failed at deadline");
        auto r=slim?decode32(id):decode(id);
        need(d.private_capacity==(live?r.k:0) && d.private_count==(live?r.stock():0),"owner");
        for(int i=0;i<9;i++){
            d.code=d.owner_code=2;d.request=i==0;d.confirm=i==1;tick(live&&i==8);
        }
        int reply=live?(d.held?HOLD:int(d.word)):-1;
        if(live)need(reply==r.ask(2) && (!simple||reply==1),"tray answer");
        std::cout<<"{\"id\":"<<id<<",\"depth\":"<<depth<<",\"budget\":"<<budget
            <<",\"hit\":"<<hit<<",\"decision\":"<<at<<",\"armed\":"<<live
            <<",\"tray\":"<<reply<<",\"stock\":"<<r.stock()<<",\"capacity\":"<<r.k<<"}";
    }
};
int main(){
    Bench b;
    std::cout<<"[";
    bool sep=false;
    for(int f:{15,16}){
        U id=first(f);
        for(int cap:{16,17,(slim?729:786)}){
            if(sep)std::cout<<",";
            sep=true;b.trial(id,f+1,cap,true);
        }
    }
    U id;int depth;
    while(std::cin>>id>>depth)for(int cap:{depth-1,depth,(slim?729:786)}){
        std::cout<<",";b.trial(id,depth,cap,false);
    }
    std::cout<<"]\n";
}
