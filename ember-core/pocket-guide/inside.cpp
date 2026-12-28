// Choose one valid owner with a common capacity HOLD per segment using
// the scalar ordering. Observe a fixed public schedule while the same
// 96-bit ROM row drives three different private computations.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <vector>
#include <array>
using namespace peach;
constexpr bool small=SIZE_BITS==32;
using View=std::array<U,11>;
struct Record {U lo,hi,id=0;int k=0,n=0;};
Record spans[48];
void select_examples(){
    for(auto& r:spans)std::cin>>r.lo>>r.hi;
    need(bool(std::cin),"ranges");
    U cursor=1;
    int ix=0;
    auto visit=[&](const Spec& s,int slots,int stride,const Profile& allowed){
        U end=cursor+U(slots)*stride;
        if(cursor==spans[ix].hi)ix++;
        need(ix<48 && cursor>=spans[ix].lo && end<=spans[ix].hi,"not a packet boundary");
        auto& r=spans[ix];
        if(!r.id && (s.kind!=Wide||(s.t*s.q-s.y<=255&&s.t*s.q-s.y-anchor(s)>=7))){
            for(int i=0;i<slots && !r.id;i++)try{
                U key=cursor+U(i)*stride;
                auto d=small?unpack32(s,allowed,i,0,key):restore(s,i,0,key);
                if(d.ask(0)==HOLD){r.id=key;r.k=d.k;r.n=d.stock();}
            }catch(const std::invalid_argument&){}
        }
        cursor=end;
    };
    if(small)corpus_blocks(visit);
    else blocks([&](const Spec& s,int n,int stride){visit(s,n,stride,{});});
    need(ix==47 && cursor==spans[47].hi,"last address");
    for(auto& r:spans)need(r.id>=r.lo && r.id<r.hi,"no example");
}

struct Trial {
    Vfirst_light d;
    int ready=small?2035:1946;
    U work=0,skipped=0,strobe=0,hit=0;
    std::vector<View> trace;
    std::vector<int> private_step;
    void observe(){
        trace.push_back({d.armed,d.decoded,d.failed,d.old_enabled,d.write_enable,d.finished,
                         d.stage,d.section,d.visible,d.held,d.word});
        private_step.push_back((d.which<<2)|(d.evaluating<<1)|d.jumping);
        need(!d.write_enable && !d.failed && (d.visible || (!d.word&&!d.held)),"unexpected output");
    }
    void tick(int j){
        d.clk=0;d.eval();
        if(j)observe();
        if(j && d.evaluating)work++;
        if(j && d.jumping)skipped++;
        if(j && d.match_here)hit=j;
        d.clk=1;d.eval();observe();strobe+=d.visible;
    }
    void run(int door,int piece){
        const auto& r=spans[3*door+piece];
        d.saved=r.id;d.offer=0;d.reset_n=d.request=d.confirm=d.stop=0;
        d.source_bound=d.source_quiet=0;
        d.bound=d.write_done=d.allow_capacity=d.allow_move=1;
        d.permit=63;d.code=d.owner_code=15;tick(0);d.reset_n=1;
        for(int t=1;t<=ready;t++){
            tick(t);need(d.armed==(t==ready)&&!d.visible,"deadline");
            need(d.row_probe==door,"row address");
            if(d.evaluating)need(d.which==piece,"wrong segment");
        }
        if(!(d.private_count==r.n && d.private_capacity==r.k && hit>0 && skipped==2)){
            std::cerr<<"door "<<door<<" piece "<<piece<<" id "<<r.id<<" want "<<r.k<<","<<r.n
                     <<" got "<<int(d.private_capacity)<<","<<int(d.private_count)<<" hit "<<hit<<" skipped "<<skipped<<"\n";
            need(false,"owner");
        }
        for(int veto=0;veto<2;veto++){
            for(int t=0;t<10;t++){
                d.code=d.owner_code=0;d.request=t==0;d.confirm=t==1;
                d.permit=veto&&t==8?0:63;
                tick(ready+10*veto+t+1);
                need(d.visible==(!veto&&t==8) && d.held==d.visible,"answer");
            }
        }
        need(strobe==1,"veto");
        std::cout<<"{\"id\":"<<r.id<<",\"work\":"<<work<<",\"match\":"<<hit
                 <<",\"k\":"<<r.k<<",\"stock\":"<<r.n<<",\"reply\":"<<ready+9<<"}";
    }
};

int main(){
    select_examples();
    std::cout<<"[";
    for(int i=0;i<16;i++){
        Trial t[3];
        if(i)std::cout<<",";
        std::cout<<"{\"route\":"<<i<<",\"examples\":[";
        for(int j=0;j<3;j++){if(j)std::cout<<",";t[j].run(i,j);}
        std::cout<<"],\"points\":"<<t[0].trace.size()<<",\"different\":[";
        for(int j=0;j<3;j++){
            auto& a=t[j];auto& b=t[(j+1)%3];
            need(a.trace==b.trace,"public divergence");
            U different=0;
            for(unsigned p=0;p<a.trace.size();p++)different+=a.private_step[p]!=b.private_step[p];
            need(different>0,"private negative control");
            if(j)std::cout<<",";
            std::cout<<different;
        }
        std::cout<<"],\"public\":0}";
    }
    std::cout<<"]\n";
}
