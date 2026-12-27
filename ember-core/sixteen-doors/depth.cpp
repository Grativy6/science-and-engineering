// Use the simulated reader on both boundary IDs of every spare group.
// Only test circuitry can see which individual width sums were needed.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace peach;
constexpr bool small=SIZE_BITS==32;
struct Sample {Spec s;int slot,base;U id;};
struct Band {Sample first,last;int low,high;};
std::vector<Band> groups;
Vfirst_light d;
void pulse(){d.clk=1;d.eval();d.clk=0;d.eval();}
void record(){
    U cursor=1;
    auto visit=[&](const Spec& s,int slots,int span){
        U end=cursor+U(slots)*span;
        if(s.kind==Spare){
            int a=1,b=0,T=254+s.p-(s.x==maximal(s.p)?0:s.x);
            while(s.w>b){
                a=b+1;
                b=std::min({255,T,a+7424/std::min(s.x,T-a+1)-1});
                int h=std::min(s.x,T-a+1);
                if(h>60)b=std::min(b,a+(729-h)/12);
                if(small && s.p==1 && s.x%7==0 && s.x!=420 && a<=6)b=std::min(6,b);
            }
            if(groups.empty()||groups.back().first.s.p!=s.p||
               groups.back().first.s.x!=s.x||groups.back().low!=a)
                groups.push_back({{s,0,0,cursor},{},a,b});
            groups.back().last={s,slots-1,span-1,end-1};
        }
        cursor=end;
    };
    if(small)corpus_blocks([&](const Spec& s,int n,int stride,const Profile&){visit(s,n,stride);});
    else blocks(visit);
}
struct Half {U tick,a,b,g,mass,offset;};
unsigned fired=0,resets=0;
void trial(const Sample& v,bool trace=false,int cut=-1){
    auto ref=restore(v.s,v.slot,v.base,v.id);
    d.reset_n=0;d.saved=v.id;d.offer=0;d.stop=0;d.bound=1;d.write_done=1;
    d.confirm=d.request=d.source_bound=d.source_quiet=0;
    d.code=d.owner_code=15;d.allow_move=d.allow_capacity=1;d.permit=63;
    d.clk=0;d.eval();pulse();d.reset_n=1;d.eval();
    unsigned time=0,work=0,found=0,match=0,original=0;
    bool interrupted=false;
    std::vector<Half> halves;
    while(!d.armed){
        need(!d.failed&&!d.visible&&!d.word&&!d.held&&!d.write_enable&&time<4096,"startup");
        need(!(d.running && d.searching),"two concurrent paths");
        if(d.stage==7){
            ++work;
            if(!interrupted && int(work)==cut){
                need(d.searching,"cut inside seek");
                d.reset_n=0;pulse();d.reset_n=1;d.eval();
                time=work=found=match=original=0;
                interrupted=true;resets++;halves.clear();continue;
            }
            if(work==1)original=d.offset_probe;
            if(d.searching&&d.end_step)
                halves.push_back({work,d.left_probe,d.middle_probe,d.g_probe,d.mass_probe,d.offset_probe});
            if(d.hit_probe){
                need(!found,"two spare matches");
                found=work;
                need(d.width_probe==v.s.w && d.local_probe==v.s.y,"selected wrong position");
            }
        }
        if(d.match_here)match=time+1;
        pulse();time++;
    }
    need((cut<0||interrupted)&&match&&found&&work==(small?729:786),"budget");
    need(time==(small?4070:3944)&&ref.stock()==d.private_count&&ref.k==d.private_capacity,"owner");
    for(int job=0;job<7;job++){
        for(int t=0;t<9;t++){
            d.request=t==0;d.confirm=t==1;d.code=d.owner_code=job;pulse();
            need(bool(d.visible)==(t==8) && !d.write_enable,"response");
        }
        need((d.held?HOLD:int(d.word))==ref.ask(job),"answer");
        pulse();
    }
    fired++;
    if(trace){
        need(found==723,"deepest replay");
        std::cout<<"{\"id\":"<<v.id<<",\"match\":"<<match<<",\"found\":"<<found
                 <<",\"initial\":"<<original<<",\"width\":"<<v.s.w<<",\"phase\":"<<v.s.y
                 <<",\"stock\":"<<ref.stock()<<",\"capacity\":"<<ref.k<<",\"halves\":[";
        bool comma=false;
        for(auto h:halves){
            if(comma)std::cout<<",";
            comma=true;std::cout<<"["<<h.tick<<","<<h.a<<","<<h.b<<","<<h.g<<","<<h.mass<<","<<h.offset<<"]";
        }
        std::cout<<"]}";
    }
}
int main(){
    record();
    need(groups.size()==(small?134:125),"coverage");
    for(const auto& p:groups){trial(p.first);trial(p.last);}
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"groups\":"<<groups.size()<<",\"longest\":[";
    U start,last;std::cin>>start>>last;
    auto spec=small?decode32(start):decode(start);
    need(spec.s.kind==Spare && spec.s.w==52 && spec.s.y==98 && spec.s.x==105 &&
         (last+1-start)%204==0,"extremes");
    Sample a={spec.s,0,0,start},b={spec.s,int((last+1-start)/204)-1,203,last};
    trial(a,true);std::cout<<",";trial(b,true);
    for(int n:{1,11,12,13,24,312,623,624})trial(b,false,n);
    std::cout<<"],\"loads\":"<<fired<<",\"resets\":"<<resets<<"}\n";
}
