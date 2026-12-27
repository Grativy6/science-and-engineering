// Exhaustive finite differential test. Only the checker retains fixtures.
// No prior table or batch index is linked into the production header.
#include "corpus.hpp"
#include <iostream>
#include <fstream>
#include <vector>
#include <map>
#include <set>
#include <chrono>
#include <random>
using namespace peach;
struct Row{
    Profile p;
    std::vector<std::pair<int,int>> owners;
    std::vector<unsigned short> curve;
};
int byte(std::istream& f){int b=f.get();need(b>=0,"truncated");return b;}
int value(std::istream& f){int a=byte(f);return a+(byte(f)<<8);}
Row load(std::istream& f){
    Row r;
    for(int k=1;k<=7;k++){
        int a=byte(f),h=byte(f);
        if(a<=h)r.p.set(k,a,h);
    }
    r.p.same=byte(f);
    int n=value(f);
    while(n--){int x=byte(f);int k=byte(f);r.owners.emplace_back(x,k);}
    for(int i=0;i<(256-r.p.width())*7;i++)r.curve.push_back(value(f));
    return r;
}
void describe(const Profile& p){
    std::cerr<<"profile "<<p.same;
    for(int k=1;k<=7;k++)if(has(p.mask,k))
        std::cerr<<"  k="<<k<<" "<<int(p.low[k])<<".."<<int(p.high[k]);
    std::cerr<<"\n";
}
struct Block{U first=0;int slots=0,span=0;Profile permitted{};};
struct Stats{U worlds=0,profiles=0,moves=0,open=0,held=0,rolled=0;};
void test(const Row& row,const Spec& s,const Block& block,Stats& stats,bool small=false){
    int w=row.p.width();
    need(block.first&&block.span>=256-w,"unrankable profile");
    for(auto [r,k]:row.owners){
        int j=small?compact_slot(s,block.permitted,r,k):slot(s,r,k);
        need(0<=j&&j<block.slots,"unrankable owner");
        U id=block.first+U(j)*block.span;
        auto d=small?unpack32(s,block.permitted,j,0,id):restore(s,j,0,id);
        need(d.width==w && d.offset==r && d.k==k,"lost stock or capacity");
        for(int b=0;b<=255-w;b++){
            d.base=b;d.id=id+b;
            for(int q=0;q<7;q++){
                int a=d.ask(q),target=row.curve[7*b+q];
                if(a!=target){
                    std::cerr<<"mode "<<s.kind<<" base "<<b<<" rel "<<r<<" k "<<k<<" q "<<q
                             <<" want "<<target<<" got "<<a<<"\n";
                    need(false,"changed response");
                }
                if(a==HOLD)stats.held++;else stats.open++;
            }
            for(int z=-3;z<=3;z++)if(z){
                int next=b+z;
                bool legal=next>=0&&next+w<=255;
                bool yes=d.move(z);
                need(yes==legal && d.id==id+(legal?next:b) &&
                     d.stock()==r+(legal?next:b) && d.k==k,"move");
                if(legal)need(d.move(-z)&&d.id==id+b,"reverse");
                stats.moves++;
            }
            stats.worlds++;
        }
    }
    stats.profiles++;
}
Row stress(std::mt19937& rng,int i){
    std::set<std::pair<int,int>> slots;
    int p=1+rng()%6,q=p+1+rng()%(7-p);
    int w=i%4==0?1+rng()%6:1+rng()%255;
    auto add=[&](int x,int k){slots.emplace(x,k);};
    add(0,p);add(w,q);
    if(i%4==1){
        slots.clear();
        int t=1+rng()%std::max(1,255/q);
        for(int k=p;k<=q;k++){
            int h=t*k-int(rng()%k),l=t*k-int(rng()%k);
            add(h,k);add(l,k);
        }
        if(slots.begin()->first==slots.rbegin()->first)add(t*q,q);
    }else if(i%4==2){
        slots.clear();int f=rng()%256;
        for(int k=p;k<=q;k++)for(int x=mod(-f,k);x<=w;x+=k)
            if((rng()&3)==0)add(x,k);
        if(slots.empty()||slots.begin()->first==slots.rbegin()->first){add(0,p);add(w,q);}
    }else{
        int count=rng()%18;
        while(count--)add(rng()%(w+1),p+rng()%(q-p+1));
    }
    Row result;
    int off=slots.begin()->first;
    w=slots.rbegin()->first-off;
    need(w>=1,"stress generator");
    for(auto [n,k]:slots){
        int x=n-off;
        auto& a=result.p;
        if(!has(a.mask,k))a.set(k,x,x);
        if((x-a.low[k])%k)a.same=false;
        a.high[k]=x;
    }
    for(auto pair:{*slots.begin(),*slots.rbegin()})result.owners.emplace_back(pair.first-off,pair.second);
    for(int b=0;b<=255-w;b++)for(int job=0;job<7;job++){
        int v=-1;
        for(auto [n,k]:slots){
            int now=raw(n-off+b,k,job);
            if(v>=0&&v!=now){v=HOLD;break;}
            v=now;
        }
        result.curve.push_back(v);
    }
    return result;
}
int main(){
    using clock=std::chrono::steady_clock;
    std::ifstream f("old.bin",std::ios::binary);need(f.good(),"fixture");
    std::map<Spec,Block> requests;
    std::vector<Row> rows;
    while(f.peek()!=-1){auto row=load(f);requests[classify(row.p)]={};rows.push_back(std::move(row));}
    const size_t lab=rows.size();
    std::mt19937 rng(1224);
    for(int i=0;i<4096;i++){
        auto row=stress(rng,i);requests[classify(row.p)]={};rows.push_back(std::move(row));
    }
    U cursor=1,visited=0;
    U sizes[9]={},kinds[9]={};
    blocks([&](const Spec& s,int n,int span){
        auto it=requests.find(s);
        if(it!=requests.end()){
            need(!it->second.first,"duplicate descriptor");
            it->second={cursor,n,span};
        }
        sizes[s.kind]+=U(n)*span;
        cursor+=U(n)*span;visited++;
    });
    need(cursor<=1ULL<<33,"rank overflow");
    Stats old,extra;std::set<int> booted;
    std::vector<U> probes;
    for(size_t i=0;i<rows.size();i++){
        const auto& row=rows[i];
        try{
            auto s=classify(row.p);auto block=requests.at(s);
            test(row,s,block,i<lab?old:extra);
            if(i<lab)kinds[s.kind]++;
            if(booted.insert(s.kind).second){
                auto [r,k]=row.owners.back();
                U code=enroll(row.p,r,k);
                auto rebuilt=decode(code);
                need(rebuilt.stock()==r&&rebuilt.k==k,"cold decode");
                probes.push_back(code);
            }
        }catch(...){describe(row.p);throw;}
    }
    need(old.profiles==25644&&old.worlds==27160747&&booted.size()==9,"full corpus");
    // An admissible arbitrary prior outside the tested two-lab restriction.
    Profile outside;
    outside.set(1,0,14);outside.set(2,1,1);outside.set(7,6,6);
    auto general=decode(enroll(outside,1,2));
    need(general.ask(3)==HOLD && general.move(1) && general.ask(3)==0,"wide-prior control");
    bool refused=false;
    try{(void)enroll32(outside,1,2);}catch(const std::invalid_argument&){refused=true;}
    need(refused,"specialization must reject");
    U sum=0;
    auto begin=clock::now();
    for(auto x:probes)sum+=decode(x).stock();
    auto elapsed=std::chrono::duration_cast<std::chrono::microseconds>(clock::now()-begin).count();
    std::map<Spec,Block> requests32;
    for(size_t i=0;i<lab;i++)requests32[classify(rows[i].p)]={};
    U head=1,groups=0;
    corpus_blocks([&](const Spec& s,int n,int span,const Profile& a){
        auto it=requests32.find(s);
        if(it!=requests32.end()){
            need(!it->second.first,"duplicate descriptor 32");
            it->second={head,n,span,a};
        }
        head+=U(n)*span;groups++;
    });
    need(head<=1ULL<<32,"32-bit overflow");
    Stats small;
    std::set<int> modes;probes.clear();
    for(size_t i=0;i<lab;i++){
        const auto& row=rows[i];
        try{
            auto s=classify(row.p);auto block=requests32.at(s);
            test(row,s,block,small,true);
            if(modes.insert(s.kind).second){
                auto [r,k]=row.owners.back();
                U code=enroll32(row.p,r,k);
                auto rebuilt=decode32(code);
                need(rebuilt.stock()==r&&rebuilt.k==k,"cold decode 32");
                probes.push_back(code);
            }
        }catch(...){describe(row.p);throw;}
    }
    need(small.worlds==old.worlds&&small.held==old.held&&small.open==old.open&&
         small.moves==old.moves&&modes.size()==9,"32-bit coverage");
    auto start32=clock::now();
    for(auto x:probes)sum+=decode32(x).stock();
    auto elapsed32=std::chrono::duration_cast<std::chrono::microseconds>(clock::now()-start32).count();
    std::cout<<"{\"unlisted_rejected\":true,\"positions\":"<<cursor-1<<",\"blocks\":"<<visited<<",\"parts\":[";
    for(int i=0;i<9;i++)std::cout<<(i?",":"")<<sizes[i];
    std::cout<<"],\"old_shapes\":[";
    for(int i=0;i<9;i++)std::cout<<(i?",":"")<<kinds[i];
    std::cout<<"],\"inputs\":"<<old.worlds<<",\"exact\":"<<old.open<<",\"holds\":"<<old.held
             <<",\"moves\":"<<old.moves<<",\"extra\":"<<extra.profiles<<",\"extra_inputs\":"<<extra.worlds
             <<",\"positions32\":"<<head-1<<",\"blocks32\":"<<groups<<",\"elapsed32_us\":"<<elapsed32
             <<",\"cold_loads_per_format\":"<<probes.size()<<",\"elapsed_us\":"<<elapsed<<",\"sum\":"<<sum<<"}\n";
}
