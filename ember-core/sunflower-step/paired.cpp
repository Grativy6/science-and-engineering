// Same control wires, distinct private records. Compare the whole declared
// recipient bundle on both sides of every rising edge. Inspect internal pins
// separately as positive controls. Only the memory model sees the saved ID.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <stdexcept>
#include <tuple>
using namespace peach;
struct Pair {
    Vfirst_light a,b;
    U tick=0,observed=0,strobe=0,holds=0,commit=0;
    U hit_a=0,hit_b=0,match_changes=0,owner_changes=0,data_changes=0;
    void check(){
        need(a.visible==b.visible && a.held==b.held && a.word==b.word,"recipient mismatch");
        need(a.visible || (!a.held && !a.word),"quiet payload");
        need(a.armed==b.armed && a.decoded==b.decoded && a.failed==b.failed &&
             a.old_enabled==b.old_enabled && a.write_enable==b.write_enable &&
             a.finished==b.finished && a.stage==b.stage && a.section==b.section,"control mismatch");
        observed++;
        if(a.match_here!=b.match_here)match_changes++;
        if(a.private_capacity!=b.private_capacity || a.private_count!=b.private_count)owner_changes++;
        if(a.write_enable && a.new_word!=b.new_word)data_changes++;
    }
    void edge(int code=-1,int confirm=-1,bool permitted=true,bool reset=false,bool store=false){
        for(auto d:{&a,&b}){
            d->clk=0;d->reset_n=!reset;d->bound=1;d->stop=0;
            d->request=code>=0;d->confirm=confirm>=0;
            d->code=code<0?15:code;d->owner_code=confirm<0?15:confirm;
            d->permit=permitted?63:0;d->allow_capacity=d->allow_move=1;
            d->offer=0;d->source_quiet=d->source_bound=0;d->write_done=1;
            d->eval();
        }
        if(tick>0)check(); // no comparison of an uninitialized device before its first reset
        if(!reset){
            if(a.match_here&&!hit_a)hit_a=tick;
            if(b.match_here&&!hit_b)hit_b=tick;
        }
        bool write=a.write_enable;
        U na=a.new_word,nb=b.new_word;
        need(!write||store,"unplanned write");
        a.clk=b.clk=1;a.eval();b.eval();tick++;check();
        if(write){a.saved=na;b.saved=nb;a.eval();b.eval();commit++;check();}
        strobe+=a.visible;holds+=a.held;
        need(!a.failed,"unexpected fault");
    }
    void reset(){edge(-1,-1,true,true);need(!a.armed&&!a.visible,"bad reset");}
    void wake(){
        reset();
        for(int i=1;i<=64815;i++){
            edge();need(bool(a.armed)==(i==64815)&&!a.visible,"clock");
        }
    }
    void query(int job,int want,bool veto=false){
        for(int t=0;t<9;t++){
            edge(t==0?job:-1,t==1?job:-1,!veto||t!=8);
            need(bool(a.visible)==(t==8&&!veto),"strobe");
        }
        if(!veto)need((a.held?HOLD:int(a.word))==want,"answer");
        edge();
    }
    void run(U x,U y,bool same){
        a.saved=x;b.saved=y;
        // Identical, preselected reset schedules, independent of either match.
        reset();for(int i=0;i<34000;i++)edge();
        reset();for(int i=0;i<59000;i++)edge();
        wake();
        query(2,3);query(0,HOLD);query(2,3,true);
        // Commit one peach, then lose power before the outward receipt.
        for(int t=0;t<10;t++){
            edge(t==0?8:-1,t==1?8:-1,true,false,true);
            need(!a.visible,"too early");
        }
        need(commit==1 && a.saved==x+1 && b.saved==y+1,"private update");
        wake();
        query(2,3);query(0,HOLD);
        need(holds==2&&strobe==4&&owner_changes>0&&data_changes>0,"positive controls");
        need((hit_a==hit_b)==same && (match_changes==0)==same,"private selection control");
        std::cout<<"{\"same_group\":"<<(same?"true":"false")<<",\"ids\":["<<x<<","<<y
                 <<"],\"edges\":"<<tick<<",\"samples\":"<<observed<<",\"replies\":"<<strobe
                 <<",\"holds\":"<<holds<<",\"writes\":"<<commit<<",\"match_ticks\":["<<hit_a<<","<<hit_b
                 <<"],\"match_differences\":"<<match_changes<<",\"owner_differences\":"<<owner_changes
                 <<",\"storage_differences\":"<<data_changes<<",\"public_differences\":0}";
    }
};
int main(){
    Profile p,q;
    p.set(6,17,17);p.set(7,19,19);
    q.set(2,5,5);q.set(5,14,14);
    U x=enroll(p,17,6),y=enroll(p,19,7),z=enroll(q,5,2);
    need(x!=y&&x!=z,"distinct owners");
    std::cout<<"[";
    {Pair ab;ab.run(x,y,true);}
    std::cout<<",";
    {Pair ac;ac.run(x,z,false);}
    std::cout<<"]\n";
}
