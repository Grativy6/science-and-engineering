// Find reference owners in one scalar pass. Invalid positions still count.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <array>
using namespace peach;
constexpr bool compact=SIZE_BITS==32;
struct Point{U id; int scan,peak,k=0,n=0,answer=-1;};
std::array<Point,48> points;
Vfirst_light d;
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
void reference(){
    U cursor=1;int ix=0;
    auto read=[&](const Spec& s,int n,int stride,const Profile& allowed){
        U end=cursor+U(n)*stride;
        if(ix<48 && points[ix].id<end){
            auto& p=points[ix++];
            need(p.id==cursor,"wrong leaf");
            if(s.kind!=Wide || (s.t*s.q-s.y<=255 && s.t*s.q-s.y-anchor(s)>=7))try{
                auto row=compact?unpack32(s,allowed,0,0,cursor):restore(s,0,0,cursor);
                p.k=row.k;p.n=row.stock();p.answer=row.ask(2);
            }catch(const std::invalid_argument&){}
        }
        cursor=end;
    };
    if(compact)corpus_blocks(read);else blocks([&](const Spec& s,int n,int span){read(s,n,span,{});});
    need(ix==48,"reference gap");
}
int main(){
    int cut,work,capture,ready,reply;
    std::cin>>cut>>work>>capture>>ready>>reply;
    for(auto& p:points)std::cin>>p.id>>p.scan>>p.peak;
    need(bool(std::cin),"stimulus");
    reference();
    int limits=0,seen=0;
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"events\":"<<EVENTS<<",\"cut\":"<<cut<<",\"rows\":[";
    for(auto p:points){
        bool tight=p.scan+p.peak==(compact?1852:1833);
        if(tight){need(p.k,"tight word must be legal");limits++;}
        bool pass=p.k && !(tight&&cut);
        d.reset_n=d.stop=d.request=d.confirm=d.offer=d.source_quiet=d.source_bound=0;
        d.bound=d.write_done=d.allow_capacity=d.allow_move=1;
        d.saved=p.id;d.code=d.owner_code=15;d.permit=63;d.eval();
        for(int j=0;j<EVENTS;j++)fire(j);
        d.reset_n=1;d.eval();
        int cost=0,scan=0,skips=0,hit=0,terminal=0;
        for(int e=1;e<=ready*EVENTS;e++){
            scan+=d.scan;skips+=d.skip_step;
            need(!d.scan||!d.pre,"arithmetic overlap");
            if(d.pre){
                cost++;
                if(d.reveal&&!hit)hit=cost;
            }
            fire((e-1)%EVENTS);
            if(!terminal&&(d.chosen_ok||d.chosen_bad))terminal=e;
            need(!d.visible&&!d.word&&!d.held&&!d.write_enable,"early output");
            need(d.armed==(pass&&e>(ready-1)*EVENTS),"arming");
            need(d.failed==(!pass&&e>(capture-1)*EVENTS),"refusal");
        }
        need(terminal==work && scan==p.scan && skips==2,"scan timing");
        need(scan+cost==(compact?1852:1833)-cut,"shared time");
        need(hit==(tight&&cut?0:p.peak),"actual depth");
        if(pass)need(d.private_count==p.n && d.private_capacity==p.k,"wrong owner");
        else need(!d.private_count&&!d.private_capacity,"refused state");
        for(int t=1;t<=10;t++){
            d.code=d.owner_code=2;d.request=t==1;d.confirm=t==2;d.eval();
            for(int j=0;j<EVENTS;j++){
                fire(j);need(d.visible==(pass&&t==9)&&!d.write_enable,"response");
                if(d.visible)need((d.held?HOLD:int(d.word))==p.answer && ready+t==reply,"wrong reply");
            }
        }
        if(seen++)std::cout<<",";
        std::cout<<"["<<p.id<<","<<p.k<<","<<scan<<","<<p.peak<<","<<cost<<","<<hit<<","<<pass<<","<<p.answer<<"]";
    }
    std::cout<<"],\"limits\":"<<limits<<",\"reply\":"<<reply<<"}\n";
}
