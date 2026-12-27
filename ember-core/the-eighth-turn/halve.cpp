#include "Vhalve.h"
#include "corpus.hpp"
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace peach;
static constexpr bool compact=SIZE_BITS==32;
Vhalve d;
U groups=0,empty_groups=0,steps=0,checks=0,peak=0,start_id=0,last_id=0;
U widths[256],first[256],past[256],final_addr[256];
int highest[256];
void edge(){d.clk=1;d.eval();d.clk=0;d.eval();}
void visit(int a,int b,U time){
    if(a==b){
        if(highest[a]>=0){
            U cost=time+highest[a]+1;
            if(cost>peak){
                peak=cost;
                start_id=final_addr[a];
                last_id=past[a]-1;
            }
        }
        return;
    }
    int mid=(a+b)/2;
    d.a=a;d.b=mid;
    int last=std::min(int(d.T),mid+int(d.L)-1);
    U sum=0;
    for(int w=a;w<=mid;w++)sum+=widths[w];
    for(int g=a;g<=last;g++){
        d.endpoint=g;d.eval();
        need(bool(d.complete)==(g==last),"half deadline");
        if(g==last)need(d.weight==sum,"wrong half weight");
        edge();steps++;
    }
    checks++;empty_groups+=sum==0;
    visit(a,mid,time+last-a+1);visit(mid+1,b,time+last-a+1);
}
int main(){
    d.clk=d.reset_n=0;edge();d.reset_n=1;
    U cursor=1;
    // Old generator, original width-first order. Capture only spare leaves.
    struct Row{int m,L,w,f;U start,end;};
    std::vector<Row> rows;
    auto take=[&](const Spec& s,int n,int stride){
        U past=cursor+U(n)*stride;
        if(s.kind==Spare)rows.push_back({s.p,s.x,s.w,s.y,cursor,past});
        cursor=past;
    };
    if(compact)corpus_blocks([&](const Spec& s,int n,int stride,const Profile&){take(s,n,stride);});
    else blocks(take);
    size_t next=0;
    for(int m=1;m<=6;m++){
        int mx=maximal(m);
        for(int L=2*m;L<=mx;L+=m){
            int test=1,mask=0;
            for(int k=m;k<=7;k++)if(L%k==0){
                test=std::lcm(test,k);mask|=1<<(k-1);
            }
            if(test!=L)continue;
            d.ks=mask;d.L=L;d.m=m;
            int T=254+m-(L==mx?0:L);
            d.T=T;
            std::fill_n(widths,256,0);std::fill_n(highest,256,-1);
            while(next<rows.size()&&rows[next].m==m&&rows[next].L==L){
                auto r=rows[next++];
                if(!widths[r.w])first[r.w]=r.start;
                highest[r.w]=r.f;widths[r.w]+=r.end-r.start;
                past[r.w]=r.end;final_addr[r.w]=r.start;
            }
            for(int a=1,b=0;a<=std::min(255,T);a=b+1){
                int h=std::min(L,T-a+1);
                b=std::min({255,T,a+7424/h-1});
                if(h>230)b=std::min(b,a+15);
                else if(h>200)b=std::min(b,a+31);
                if(compact&&m==1&&L%7==0&&L!=420&&a<=6)b=std::min(b,6);
                groups++;visit(a,b,0);
            }
        }
    }
    need(next==rows.size()&&peak<=1368,"domain or clock");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"bands\":"<<groups<<",\"checks\":"<<checks
             <<",\"zero\":"<<empty_groups<<",\"edges\":"<<steps<<",\"peak\":"<<peak
             <<",\"start\":"<<start_id<<",\"last\":"<<last_id<<"}\n";
}
