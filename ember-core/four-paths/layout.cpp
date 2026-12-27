// Build-time only. Fold every old description into its original interval.
// Keep only three boundaries for each compiled format. Never store a catalog.
#include "corpus.hpp"
#include <iostream>
using namespace peach;
void count(bool slim){
    U cursor=1, first=0,second=0,third=0;
    auto visit=[&](const Spec& s,int n,int stride){
        if(!first && s.kind==Spare && s.p>1)first=cursor;
        if(!second && s.kind==Wide)second=cursor;
        if(!third && s.kind==Crate && s.w>(slim?2:3))third=cursor;
        cursor+=U(n)*stride;
    };
    if(slim)corpus_blocks([&](const Spec&s,int n,int stride,const Profile&){visit(s,n,stride);});
    else blocks(visit);
    need(1<first&&first<second&&second<third&&third<cursor,"empty region");
    need(cursor==(slim?4201456088ULL:7433170328ULL),"range end");
    std::cout<<"["<<first<<","<<second<<","<<third<<"]";
}
int main(){std::cout<<"[";count(true);std::cout<<",";count(false);std::cout<<"]\n";}
