// Build-time only. Stream old intervals once and keep seven format cuts.
// The BITS-specific RTL contains no per-entry or packet directory.
#include "corpus.hpp"
#include <iostream>
using namespace peach;

static int path(const Spec& s,bool slim){
    if(s.kind<Spare)return 0;
    if(s.kind==Spare){
        if(s.p==1)return s.x<=3?0:1;
        return s.p==2||(s.p==3&&s.x<=60)?2:3;
    }
    if(s.kind==Wide||s.kind==Narrow)
        return s.p==6||(slim&&s.p==5&&s.q==7)?5:4;
    if(s.w<=(slim?2:3))return 5;
    int last=slim?4:5;
    return s.w<last||(s.w==last && s.x<=(slim?121:119))?6:7;
}
void count(bool slim){
    U cursor=1;
    int route=0;
    std::cout<<"[";
    auto visit=[&](const Spec& s,int n,int stride){
        int next=path(s,slim);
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
    need(route==7 && cursor==(slim?4201456088ULL:7433170328ULL),"coverage");
    std::cout<<"]";
}
int main(){std::cout<<"[";count(true);std::cout<<",";count(false);std::cout<<"]\n";}
