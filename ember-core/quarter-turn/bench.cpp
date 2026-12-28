// Both public and private edges are explicit. One step per active edge
// at most. No request is issued until after the owner is armed.
#include "Vfirst_light.h"
#include <iostream>
#include <cstdint>
#include <stdexcept>
using U=uint64_t;
Vfirst_light d;
U key;
int rate,edge,limit,capture,arm,reply;
void expect(bool ok,const char* why){
    if(!ok){
        std::cerr<<"key "<<key<<" rate "<<rate<<" event "<<edge<<" stage "<<int(d.stage)
                 <<" raw "<<int(d.raw_ready)<<","<<int(d.raw_error)<<" armed "<<int(d.armed)
                 <<" visible "<<int(d.visible)<<" expected "<<limit<<std::endl;
        throw std::runtime_error(why);
    }
}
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
void quiet(){
    expect(!d.request&&!d.confirm&&!d.visible&&!d.word&&!d.held&&!d.write_enable,"early output");
}
void reset(){
    d.reset_n=0;d.clk=0;d.stop=d.request=d.confirm=d.offer=d.source_bound=d.source_quiet=0;
    d.code=d.owner_code=15;d.saved=key;d.write_done=d.allow_capacity=d.allow_move=d.bound=1;
    d.permit=63;d.eval();for(int j=0;j<EVENTS;j++)fire(j);
    expect(!d.armed&&!d.failed&&!d.decoded,"reset");quiet();
    d.reset_n=1;d.eval();
}
int main(){
    int n;
    std::cin>>rate>>n>>limit>>capture>>arm>>reply;
    int passes=0,answers=0,divs=0,stops=0;
    std::cout<<"{\"samples\":[";
    for(int row=0;row<n;row++){
        int live,k,stock,job,want,door,work,when;
        std::cin>>key>>live>>k>>stock>>job>>want>>door>>work>>when;
        expect(bool(std::cin),"stimulus");
        reset();
        int steps=0,first=0,match=0,active=0,skips=0,nd=0;
        U dividend=0,span=0;
        for(edge=1;edge<=rate*arm;edge++){
            bool count=!first;
            if(count){
                steps++;active+=d.expand;skips+=d.skipnow;
                if(d.match_here)match=steps;
            }
            bool div=count && d.dividing && nd<17;
            if(div && nd==0){dividend=d.quotient;span=d.denominator;}
            fire((edge-1)%rate);quiet();
            if(div && ++nd==17 && span){
                expect(d.quotient==dividend/span && d.remainder==dividend%span,"division");
                divs++;
            }
            if(door>=0)expect(d.row==door,"guide address");
            if(!first&&(d.raw_ready||d.raw_error))first=edge;
            expect(bool(d.decoded)==(live&&edge>rate*(capture-1)),"capture");
            expect(bool(d.failed)==(!live&&edge>rate*(capture-1)),"fault");
            expect(bool(d.armed)==(live&&edge>rate*(arm-1)),"arming");
        }
        expect(nd==17 && first==limit&&steps==limit,"private timeline");
        if(when>=0)expect(when==match,"match step");
        if(work>=0)expect(active==work && skips==2,"guide coverage");
        if(k>=0)expect(d.private_count==stock && d.private_capacity==k,"owner");
        if(!live){
            expect(!d.private_count&&!d.private_capacity,"reserved");
            stops++;
        }else passes++;
        if(job<0)continue;
        for(int t=1;t<=10;t++){
            d.request=t==1;d.confirm=t==2;d.code=d.owner_code=job;
            d.eval();fire(0);
            expect(!d.write_enable && bool(d.visible)==(t==9),"response");
            if(t==9){
                expect(arm+t==reply && (d.held?65535:int(d.word))==want,"answer");
                answers++;
            }
            for(int j=1;j<rate;j++){
                fire(j);expect(!d.write_enable&&bool(d.visible)==(t==9),"nonprimary output");
            }
        }
        if(answers!=1)std::cout<<",";
        std::cout<<"["<<key<<","<<door<<","<<match<<","<<active<<","<<want<<"]";
    }
    std::cout<<"],\"bits\":"<<SIZE_BITS<<",\"rate\":"<<rate<<",\"loads\":"<<n
      <<",\"accepted\":"<<passes<<",\"denied\":"<<stops<<",\"answers\":"<<answers
      <<",\"divisions\":"<<divs<<",\"private_steps\":"<<limit<<",\"capture\":"<<capture
      <<",\"ready\":"<<arm<<",\"reply\":"<<reply<<"}\n";
}
