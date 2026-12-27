// Enumerate the OLD product in order. Nothing here generates an RTL input
// except clock, reset and run. Truth uses the actual tray and invoice equations.
#include "Vprobe.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
using namespace std;
constexpr bool compact=SIZE_BITS==32;
void need(bool x,const char* msg){if(!x)throw runtime_error(msg);}
struct Count{
    int total=0,roof=0,endpoints=0,bill=0,seen=0,emit=0,fast=0;
    void plus(const Count& c){
        total+=c.total;roof+=c.roof;endpoints+=c.endpoints;bill+=c.bill;
        seen+=c.seen;emit+=c.emit;fast+=c.fast;
    }
    void print()const{
        cout<<"{\"original\":"<<total<<",\"ceiling_skip\":"<<roof<<",\"endpoint_skip\":"<<endpoints
            <<",\"bill_skip\":"<<bill<<",\"tested\":"<<seen<<",\"quick\":"<<fast
            <<",\"emitted\":"<<emit<<"}";
    }
};
struct Probe{
    Vprobe d;
    int ticks=0,phases=0,later=0;
    void step(){
        phases+=d.checking;
        d.clk=1;d.eval();d.clk=0;d.eval();
        need(++ticks<=10000000,"no end");
    }
    void begin(){
        d.reset_n=d.run=d.clk=0;d.eval();step();ticks=0;
        d.reset_n=d.run=1;d.eval();
        while(!d.testing&&!d.finished){need(!d.emit,"stray emission");step();}
    }
    void observe(int w,int mask,int f,const array<int,8>& lo,const array<int,8>& hi,
                 bool one,bool answer){
        need(d.testing && d.width==w && d.caps==mask && d.phase_number==f,"group order");
        need(bool(d.quick)==one,"fast-path qualification");
        int members=0;
        for(int k=1;k<=7;k++){
            unsigned lane=(d.rows[(k-1)/2]>>(16*((k-1)%2)))&65535;
            unsigned target=255;
            if(mask&(1<<(k-1))){target=lo[k]+256*hi[k];members+=1+(hi[k]!=lo[k]);}
            need(lane==target,"skipped, duplicated or reordered a candidate");
        }
        need(d.slots==members,"owner slot count");
        int hits=0;
        do{hits+=d.emit;step();}while(!d.testing&&!d.finished);
        need(hits==int(answer),"wrong acceptance");
    }
};
struct Group{
    int w,mask,f,p=8,q=0;
    array<int,8> first{},lo{},hi{};
    bool one=false;
    Count c;
    bool used(int k)const{return mask&(1<<(k-1));}
    bool possible(){
        bool left=false,right=false;
        for(int k=1;k<=7;k++)if(used(k)){
            p=min(p,k);q=k;
            int a=0;while((a+f)%k)++a;
            if(a>w)return false;
            first[k]=a;left|=a==0;right|=(w+f)%k==0;
        }
        one=2*q+1-w>4*p-first[p];
        return left&&right;
    }
    // Deliberately ignore all shortcut predicates. Try each possible base
    // directly. Within a row the only possible member stocks are its endpoints.
    bool brute()const{
        bool tray_agreed=false,ship_agreed=false,crate_agreed=false;
        for(int b=0;b<=255-w;b++){
            int t0=-1,c0=-1,kilos0=-1;
            bool same_t=true,same_c=true,same_bill=true;
            for(int k=1;k<=7 && same_c;k++)if(used(k)){
                for(int x:{lo[k],hi[k]}){
                    int n=b+x,t=(n+k-1)/k,boxes=(t+1)/2;
                    int kg=(150*n+40*t+125*boxes+999)/1000;
                    if(t0<0){t0=t;c0=boxes;kilos0=kg;}
                    same_t&=t==t0;same_c&=boxes==c0;same_bill&=kg==kilos0;
                }
            }
            tray_agreed|=same_t&&same_c;
            ship_agreed|=same_c&&same_bill;
            crate_agreed|=same_c;
            if(compact&&tray_agreed)return false;
            if(!compact&&crate_agreed)return true;
        }
        return compact?ship_agreed&&!tray_agreed:crate_agreed;
    }
    void visit(Probe& probe){
        c.total++;
        bool roof=true,left=false,right=false,invoice=true;
        for(int k=1;k<=7;k++)if(used(k)){
            int upper=one?2*k-1:max(2*k-1,4*k-2*q+w-1);
            roof&=hi[k]<=upper;
            left|=lo[k]==0;right|=hi[k]==w;
            if(compact&&one)invoice&=(w<5||(w==5&&6+hi[k]<=2*k));
        }
        bool correct=left&&right&&brute();
        if(!roof)++c.roof;
        else if(!left||!right)++c.endpoints;
        else if(!invoice)++c.bill;
        else{
            probe.observe(w,mask,f,lo,hi,one,correct);
            c.seen++;c.fast+=one;c.emit+=correct;return;
        }
        need(!correct,"a skipped leaf was legal");
    }
    void descend(int k,Probe& probe){
        if(k==8){visit(probe);return;}
        if(!used(k)){descend(k+1,probe);return;}
        for(int a=first[k];a<=w;a+=k)for(int b=a;b<=w&&b<=a+k;b+=k){
            lo[k]=a;hi[k]=b;descend(k+1,probe);
        }
    }
};
int main(){
    Probe hardware;hardware.begin();
    Count sum;array<Count,7> by_width{};
    int groups=0,eliminated=0,nonempty=0,phases=0,largest=0;
    cout<<"{\"bits\":"<<SIZE_BITS<<",\"examples\":[";
    int examples=0;
    for(int w=1;w<=6;w++)for(int mask=1;mask<128;mask++){
        int p=8,period=1,count=0;
        for(int k=1;k<=7;k++)if(mask&(1<<(k-1))){
            period=lcm(period,k);p=min(p,k);count++;
        }
        if(count<2)continue;
        for(int f=0;f<min(period,255-w+p);f++){
            phases++;Group g{w,mask,f};if(!g.possible())continue;
            g.descend(1,hardware);sum.plus(g.c);by_width[w].plus(g.c);groups++;
            eliminated+=!g.c.seen;nonempty+=bool(g.c.emit);
            if(!g.c.seen)largest=max(largest,g.c.total);
            if((mask==63&&w==6&&f==0)||(mask==127&&w==4&&f==0)||
               (mask==3&&w==2&&f==0)||(mask==3&&w==6&&f==0)||
               (mask==7&&w==5&&f==0)||(mask==15&&w==6&&f==0)){
                if(examples++)cout<<",";
                cout<<"{\"width\":"<<w<<",\"mask\":"<<mask<<",\"phase\":"<<f<<",\"counts\":";
                g.c.print();cout<<"}";
            }
        }
    }
    need(hardware.d.finished && hardware.phases==phases,"uncompared tail");
    need(sum.total==3279886 && sum.seen+sum.roof+sum.endpoints+sum.bill==sum.total,"coverage");
    need(sum.emit==(compact?49392:256160),"legal blocks");
    cout<<"],\"by_width\":[";
    for(int i=1;i<=6;i++){if(i!=1)cout<<",";by_width[i].print();}
    cout<<"],\"totals\":";sum.print();
    cout<<",\"phases\":"<<phases<<",\"groups\":"<<groups<<",\"empty_before_test\":"<<eliminated
        <<",\"nonempty_output\":"<<nonempty<<",\"largest_family_removed\":"<<largest
        <<",\"ticks\":"<<hardware.ticks<<"}\n";
}
