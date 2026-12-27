// Co-simulation. The map groups fixture requests for differential testing only.
// The controller, enroll/decode functions and standalone terminal contain no map.
#include "Varithmetic_reader.h"
#include "corpus.hpp"
#include <fstream>
#include <iostream>
#include <vector>
#include <map>
#include <set>
using namespace peach;
constexpr int NONE=65536;
constexpr bool small=SIZE_BITS==32;
int byte(std::istream& f){int b=f.get();need(b>=0,"short fixture");return b;}
int value(std::istream& f){int lo=byte(f);return lo+(byte(f)<<8);}
struct Point{int base,n,k;std::array<int,7> want;};
struct Fixture{
    Spec tag;
    std::vector<Point> cases;
    explicit Fixture(std::istream& file){
        Profile v;
        for(int j=1;j<=7;j++){
            int l=byte(file),h=byte(file);
            if(l<=h)v.set(j,l,h);
        }
        v.same=byte(file);
        int n=value(file);
        std::vector<std::pair<int,int>> slots;
        while(n--){int a=byte(file),b=byte(file);slots.emplace_back(a,b);}
        tag=classify(v);
        for(int b=0;b<=255-v.width();b++){
            auto [r,k]=slots[b%slots.size()];
            Point x{b,r,k,{}};
            for(int& reply:x.want)reply=value(file);
            if(!b || b==(256-v.width())/2 || b==255-v.width())cases.push_back(x);
        }
    }
};
struct Step{U start=0;int span=0;Profile allowed;};
struct Bench{
    Varithmetic_reader d;
    int writes=0;
    int shown()const{return !d.visible?NONE:d.held?HOLD:int(d.word);}
    void tick(){
        d.clk=0;d.eval();
        bool commit=d.write_enable&&d.write_done;
        U new_id=d.new_word;
        need(d.write_enable||!new_id,"idle write");
        d.clk=1;d.eval();
        if(commit){d.saved=new_id;writes++;}
        d.clk=0;d.eval();
        need((d.visible||(!d.held&&!d.word))&&(!d.held||!d.word),"stray payload");
        need(!(d.old_enabled&&d.saved),"two readers");
    }
    void silent(){tick();need(shown()==NONE,"unrequested");}
    void load(const Reader& r){
        auto &s=r.s;
        d.origin=r.id-r.base;d.width=r.width;d.rel=r.offset;d.capacity=r.k;
        d.mode=s.kind;d.p=s.p;d.q=s.q;d.x=s.x;d.y=s.y;
        d.start_trays=s.t;d.last=s.r;
        d.aa=r.lower;d.bb=r.upper;
        Profile v=r.view;
        if(s.kind==Known||s.kind==Uniform)v.set(r.k,0,r.width);
        for(int j=0;j<4;j++)d.ranges[j]=0;
        for(int k=1;k<=7;k++){
            unsigned lane=has(v.mask,k)?unsigned(v.low[k])+(unsigned(v.high[k])<<8):255;
            d.ranges[(k-1)/2]|=lane<<(16*((k-1)%2));
        }
    }
    void boot(U saved,U offer=0){
        d.reset_n=0;d.confirm=d.request=d.stop=0;d.code=d.owner_code=15;
        d.bound=d.allow_move=d.allow_capacity=d.source_bound=d.source_quiet=d.write_done=1;
        d.permit=63;d.saved=saved;d.offer=offer;writes=0;
        silent();d.reset_n=1;silent();
        need(d.saved==saved&&d.old_enabled==!saved,"boot");
    }
    int act(int job,int length,int when=-1,int type=0){
        int output=NONE;
        for(int j=0;j<length;j++){
            d.request=j==0;d.code=j==0?job:15;
            d.confirm=j==1;d.owner_code=j==1?job:15;
            if(j==when){
                if(type==0)d.permit=d.allow_capacity=d.allow_move=0;
                if(type==1)d.stop=1;
                if(type==2)d.bound=0;
                if(type==3)d.owner_code=15;
            }
            tick();
            if(shown()!=NONE){
                need(output==NONE && j==(job==7?3:job>=8&&!d.held?10:8),"receipt timing");
                output=shown();
            }
        }
        return output;
    }
};
int main(){
    std::ifstream file("old.bin",std::ios::binary);
    need(file.good(),"fixtures");
    std::vector<Fixture> cases;
    std::map<Spec,Step> required;
    while(file.peek()!=-1){cases.emplace_back(file);required[cases.back().tag]={};}
    U cursor=1;
    auto visit=[&](const Spec& s,int n,int span,const Profile& allowed){
        auto x=required.find(s);
        if(x!=required.end())x->second={cursor,span,allowed};
        cursor+=U(n)*span;
    };
    if(small)corpus_blocks(visit);else blocks([&](const Spec& s,int n,int span){visit(s,n,span,{});});
    need(cursor<=(1ULL<<SIZE_BITS),"width");
    Bench b;
    auto& d=b.d;
    U inputs=0,queries=0,moves=0,cuts=0,veto=0,brownouts=0;
    std::set<int> cold;
    for(const auto& f:cases){
        const auto& s=f.tag;
        Step block=required.at(s);
        need(block.start,"missing block");
        for(const auto& sample:f.cases){
            int j=compact_slot(s,block.allowed,sample.n,sample.k),base=sample.base;
            U id=block.start+U(j)*block.span+base;
            auto r=unpack32(s,block.allowed,j,base,id);
            if(cold.insert(s.kind).second)r=small?decode32(id):decode(id);
            b.load(r);b.boot(id);
            need(d.private_count==base+sample.n&&d.private_capacity==sample.k,"owner");
            for(int q=0;q<7;q++){
                int got=b.act(q,9);
                if(got!=sample.want[q]){
                    std::cerr<<"case "<<inputs<<" mode "<<s.kind<<" id "<<id<<" q "<<q<<" want "<<sample.want[q]<<" got "<<got<<"\n";
                    need(false,"answer");
                }
                b.silent();queries++;
            }
            need(!b.writes,"read mutation");
            for(int q=8;q<=13;q++){
                int by=q<=10?q-7:10-q;
                bool legal=base+by>=0 && base+by+r.width<=255;
                b.boot(id);
                need(b.act(q,11)==(legal?1:HOLD) && d.saved==(legal?id+by:id),"movement");
                if(legal){
                    b.silent();need(b.act(q<=10?q+3:q-3,11)==1&&d.saved==id,"reverse");
                }
                moves++;
                if(inputs%128==0)for(int t=0;t<=11;t++){
                    b.boot(id);
                    int got=b.act(q,t);
                    need(got==(legal?(t==11?1:NONE):(t>=9?HOLD:NONE)),"cut receipt");
                    U saved=d.saved;
                    need(saved==(legal&&t>=10?id+by:id),"retained");
                    b.boot(saved);
                    need(d.private_count==r.stock()+(legal&&t>=10?by:0),"post cut");
                    brownouts++;
                }
            }
            for(int t=0;t<=4;t++){
                b.boot(0,id);
                need(b.act(7,t)==(t==4?1:NONE),"cutover");
                U saved=d.saved;need(saved==(t>=3?id:0),"ownership");
                b.boot(saved,id);need(d.old_enabled==(t<3),"who is active");cuts++;
            }
            if(inputs%512==0)for(int q=0;q<7;q++){
                for(int gate=0;gate<3;gate++)for(int t=0;t<9;t++){
                    b.boot(id);
                    need(b.act(q,10,t,gate)==NONE && !b.writes,"veto");
                    veto++;
                }
                b.boot(id);need(b.act(q,10,1,3)==NONE,"wrong approval");veto++;
            }
            inputs++;
        }
    }
    need(cases.size()==25644 && cold.size()==9,"domain");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"cold_examples\":"<<cold.size()<<",\"points\":"<<inputs
             <<",\"queries\":"<<queries<<",\"moves\":"<<moves<<",\"handoff_cuts\":"<<cuts
             <<",\"move_cuts\":"<<brownouts<<",\"vetoes\":"<<veto<<"}\n";
}
