// Independent comparison to the pre-existing C++ generator, one block at a time.
#include "corpus.hpp"
#include "Vinspect.h"
#include <iostream>
#include <array>
#include <stdexcept>
using namespace peach;
static constexpr bool slim=SIZE_BITS==32;
Vinspect d;
U tick=0,emitted=0,cursor=1;
std::array<U,9> section{},counts{},ends{},physical{};
U weight=0,groups=0,largest_batch=0,phase_checks=0,omitted=0;
U batches=0,largest=0,indexed=0,holes=0;
void check(bool cond,const char* reason){
    if(!cond){
        std::cerr<<"tick "<<tick<<" after "<<emitted<<" at code "<<cursor<<" phase "<<int(d.phase)
                 <<" kind "<<int(d.kind)<<" p="<<int(d.p)<<" q="<<int(d.q)<<" x="<<d.x
                 <<" y="<<d.y<<" t="<<int(d.trays)<<" w="<<int(d.width)
                 <<" slots="<<d.slots<<" span="<<d.span<<"\n";
        throw std::runtime_error(reason);
    }
}
void step(){
    d.clk=1;d.eval();d.clk=0;d.eval();
    tick++;check(tick<50000000,"no termination");
}
void advance(){
    check(d.section<9,"section");
    section[d.section]++;ends[d.section]=tick+1;
    step();
}
void consume(){
    if(d.member+1<d.repeats){d.member++;d.eval();return;}
    check(weight==d.extent,"wrong group footprint");
    if(d.group_prefix){
        groups++;
        if(d.repeats>largest_batch)largest_batch=d.repeats;
    }
    physical[d.kind]++;weight=0;d.member=0;advance();
}
void next(){
    while(!d.finished){
        if(!d.emit){advance();continue;}
        if(d.leaf_ok)break;
        check(d.group_prefix,"illegal skip outside prefix");
        omitted++;consume();
    }
}
void compare(const Spec& s,int n,int stride,const Profile& possible){
    next();
    check(!d.finished,"missing block");
    check(s.kind==d.kind,"kind");
    if(n!=d.slots || stride!=d.span)std::cerr<<"expected "<<s.kind<<" p "<<s.p<<" q "<<s.q
        <<" x "<<s.x<<" y "<<s.y<<" t "<<s.t<<" w "<<s.w<<" n "<<n<<" stride "<<stride<<"\n";
    check(n==d.slots&&stride==d.span,"layout");
    if(s.kind<=Uniform)check(s.w==d.width&&d.p==1&&d.q==7,"simple");
    if(s.kind==Spare)check(s.w==d.width&&s.p==d.p&&s.x==d.x&&s.y==d.y,"spare");
    if(s.kind==Wide||s.kind==Narrow){
        check(s.p==d.p&&s.q==d.q&&s.x==d.x&&s.y==d.y,"envelopes");
        int len=s.kind==Wide?s.r:s.w;
        if(s.kind==Wide)check(s.r==d.last && s.t==d.trays,"wide");
        else check(s.w==d.width,"narrow");
        for(int i=0;i<=len;i++){
            check(s.a[i]==((d.a>>(3*i))&7)&&s.b[i]==((d.b>>(3*i))&7),"slope");
        }
    }
    bool legal=true;Profile expected=possible;
    if(s.kind==Wide)legal=s.q*s.t-s.y<=255&&s.q*s.t-s.y-anchor(s)>=7;
    if(s.kind==Mass||s.kind==Aligned||s.kind==Crate){
        try{expected=reconstruct(s);legal=expected.width()>0;}
        catch(const std::invalid_argument&){legal=false;}
    }
    check(legal==bool(d.possible),"hole qualification");
    if(legal&&s.kind==Wide)check(s.q*s.t-s.y-anchor(s)==d.width,"wide extent");
    if(legal&&expected.mask){
        check(expected.width()==d.width,"profile extent");
        for(int k=1;k<=7;k++){
            unsigned int lane=has(expected.mask,k)?expected.low[k]+256*expected.high[k]:255;
            check(lane==((d.rows[(k-1)/2]>>(16*((k-1)%2)))&65535),"row endpoints");
        }
    }
    ++counts[s.kind];++emitted;cursor+=U(n)*stride;
    check(d.repeats>=1 && d.member<d.repeats,"invalid group width");
    if(s.kind==Wide||s.kind==Narrow){
        if(!legal)holes++;
        for(int v=0;v<n;v++){
            d.probe_slot=v;d.eval();indexed++;
            check(d.local_slot==v,"lost owner rank");
            check(s.x==d.x && s.y==d.y && (s.kind!=Wide || s.t==d.trays),"slot perturbed shape");
        }
        d.probe_slot=0;
        if(d.member==0){batches++;if(d.repeats>largest)largest=d.repeats;}
    }else if(d.group_prefix)phase_checks++;
    else check(d.repeats==1,"grouped other mode");
    weight+=U(n)*stride;consume();
}
int main(){
    d.member=0;d.probe_slot=0;d.reset_n=0;d.start=0;d.clk=0;d.eval();step();tick=0;
    d.reset_n=1;d.start=1;step();d.start=0;
    if(slim)corpus_blocks(compare);
    else blocks([](const Spec& s,int n,int span){compare(s,n,span,{});});
    next();check(d.finished && weight==0,"extra block");
    check(cursor-1==(slim?4201456087ULL:7433170327ULL),"total range");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"walk_done\":"<<tick<<",\"blocks\":"<<emitted<<",\"positions\":"<<cursor-1;
    auto print=[&](const char* name,const auto& v){
        std::cout<<",\""<<name<<"\":[";
        for(unsigned i=0;i<9;i++)std::cout<<(i?",":"")<<v[i];
        std::cout<<"]";
    };
    std::cout<<",\"tray_batches\":"<<batches<<",\"largest\":"<<largest<<",\"owner_checks\":"<<indexed<<",\"holes\":"<<holes;
    std::cout<<",\"prefix_groups\":"<<groups<<",\"largest_batch\":"<<largest_batch<<",\"prefix_checks\":"<<phase_checks<<",\"omitted_phases\":"<<omitted;
    print("physical",physical);print("ticks",section);print("counts",counts);print("ends",ends);
    std::cout<<"}\n";
}
