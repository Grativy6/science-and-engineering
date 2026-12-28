#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <vector>
using namespace peach;
constexpr bool compact=SIZE_BITS==32;
Vfirst_light d;
struct Sample{U id;int direction,delay,k=0,stock=0,answer=-1;};
void edge(int i){
    switch(i%8){
      case 0:d.clk=1;break;case 1:d.eighth=1;break;
      case 2:d.quad=1;break;case 3:d.third=1;break;
      case 4:d.clk=0;break;case 5:d.eighth=0;break;
      case 6:d.quad=0;break;default:d.third=0;
    }
    d.eval();
}
void reset(U key){
    d.reset_n=0;d.clk=d.eighth=d.quad=d.third=0;d.saved=key;
    d.stop=d.request=d.confirm=d.offer=d.source_bound=d.source_quiet=0;
    d.bound=d.write_done=d.allow_capacity=d.allow_move=1;
    d.code=d.owner_code=2;d.permit=63;d.eval();
    for(int i=0;i<8;i++)edge(i);
    d.reset_n=1;d.eval();
}
int main(){
    int count,capture,arm,reply;
    std::cin>>count>>capture>>arm>>reply;
    std::vector<Sample> rows(count);
    for(auto& s:rows)std::cin>>s.id>>s.direction>>s.delay;
    need(bool(std::cin),"stimulus");
    U cursor=1;int index=0;
    auto read=[&](const Spec& s,int n,int stride,const Profile& allowed){
        U end=cursor+U(n)*stride;
        while(index<count&&rows[index].id<end){
            auto& r=rows[index++];need(r.id>=cursor,"order");
            int j=(r.id-cursor)/stride,b=(r.id-cursor)%stride;
            if(s.kind!=Wide || (s.t*s.q-s.y<=255 && s.t*s.q-s.y-anchor(s)>=7))try{
                auto z=compact?unpack32(s,allowed,j,b,r.id):restore(s,j,b,r.id);
                r.k=z.k;r.stock=z.stock();r.answer=z.ask(2);
            }catch(const std::invalid_argument&){}
        }
        cursor=end;
    };
    if(compact)corpus_blocks(read);else blocks([&](const Spec& s,int n,int stride){read(s,n,stride,{});});
    need(index==count,"coverage");
    int rev=0,legal=0,flips=0,ix=0;
    U test_key=0;
    for(auto r:rows){
        reset(r.id);int work=0,hit=0;
        for(int t=1;t<=reply;t++){
            d.request=t==arm+1;d.confirm=t==arm+2;d.eval();
            for(int j=0;j<8;j++){
                if(j<SLOTS&&d.inside_replay&&!hit)work++;
                if(j<SLOTS&&d.stage==1&&d.revealed&&!hit){hit=1;need(!r.delay||r.delay==work,"depth");need(r.direction==d.rev,"which end");}
                edge(j);
                need(!d.write_enable,"unexpected write");
                need(bool(d.decoded)==(r.k&&t>=capture)&&bool(d.failed)==(!r.k&&t>=capture),"classification");
                need(bool(d.armed)==(r.k&&t>=arm),"arm");
                need(bool(d.visible)==(r.k&&t==reply),"response edge");
                if(d.visible)need((d.held?HOLD:int(d.word))==r.answer,"wrong reply");
                else need(!d.word&&!d.held,"quiet");
            }
        }
        need(hit==1,"no hit");
        if(r.k)need(d.private_count==r.stock&&d.private_capacity==r.k,"wrong owner");
        if(!r.k)need(!d.private_count&&!d.private_capacity,"hole");
        if(ix&&rows[ix-1].id+1==r.id&&rows[ix-1].direction!=r.direction)flips++;
        ix++;rev+=r.direction;legal+=r.k!=0;
        if(r.k&&r.direction)test_key=r.id;
    }
    need(test_key&&flips,"no opposing examples");
    int faults=0,clean=0;
    // Neutral recovery before and after one pulse at every edge of the
    // last period and on the receiving primary rise. The eighth is physical
    // even when no arithmetic bank is enabled on it.
    for(int seq=-1;seq<=27;seq++){
        bool bad=seq>=0&&seq<27;
        int offset=bad?seq/3:-1,kind=seq%3;
        reset(test_key);
        for(int t=1;t<=arm+1;t++)for(int j=0;j<8;j++){
            bool pulse=bad && (t-capture+1)*8+j==offset;
            d.bound=!(pulse&&kind==0);d.stop=pulse&&kind==1;
            d.saved=test_key+(pulse&&kind==2);d.eval();edge(j);
            need(!d.visible&&!d.write_enable&&!d.word&&!d.held,"early");
            need(bool(d.failed)==(bad&&t>=capture)&&bool(d.decoded)==(!bad&&t>=capture),"missed veto");
            need(bool(d.armed)==(!bad&&t>=arm),"veto arm");
        }
        if(bad)faults++;else clean++;
    }
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"slots\":"<<SLOTS<<",\"cases\":"<<count
        <<",\"reverse\":"<<rev<<",\"adjacent\":"<<flips<<",\"legal\":"<<legal
        <<",\"faults\":"<<faults<<",\"clean\":"<<clean<<"}\n";
}
