// Build-time only. Stream old intervals once and keep fifteen format cuts.
// The BITS-specific RTL contains no per-entry or packet directory.
#include "corpus.hpp"
#include <iostream>
using namespace peach;

static int mark(const Spec& s){
    if(s.kind<Mass)return 100000;
    if(s.kind<Spare)return 200000+s.x;
    if(s.kind==Spare)return 300000+s.p*1000+s.x;
    if(s.kind==Wide||s.kind==Narrow)return 400000+s.p*10000+s.q*1000;
    return 500000+s.w*1000+s.x;
}
void count(bool slim){
    int cuts[16];
    for(auto& c:cuts)std::cin>>c;
    need(bool(std::cin),"missing work marks");
    U cursor=1;
    int route=0;
    std::cout<<"[";
    auto visit=[&](const Spec& s,int n,int stride){
        int next=0;
        while(next<15 && mark(s)>=cuts[next+1])++next;
        if(route!=next){
            need(route+1==next,"nonconsecutive paths");
            if(route)std::cout<<",";
            std::cout<<cursor;
            route=next;
        }
        cursor+=U(n)*stride;
    };
    if(slim)corpus_blocks([&](const Spec& s,int n,int stride,const Profile&){visit(s,n,stride);});
    else blocks(visit);
    need(route==15 && cursor==(slim?4201456088ULL:7433170328ULL),"coverage");
    std::cout<<"]";
}
int main(){std::cout<<"[";count(true);std::cout<<",";count(false);std::cout<<"]\n";}
