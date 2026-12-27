// External data is limited to ROM, a single local prompt and board test inputs.
#include "Vlive_mail.h"
#include "verilated.h"
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <cstdio>
namespace {
constexpr int A=1284,B=1208,V=480,M=136,LUT=131072;
constexpr int WORDS=A*(M+A+2)+B*(A+B+2)+(V/4)*(B+1);
uint32_t bits(float x){ uint32_t b;std::memcpy(&b,&x,4);return b; }
}
extern "C" int play(int fused,int n,uint32_t seed,const int32_t* ids,
    const float* emb,const float* coeff,const uint64_t* curve,const uint64_t* exp,
    const uint32_t* packet,int32_t* tokens,uint64_t* clocks,uint32_t* trace){
    if(n<1||n>65000)return -1;
    VerilatedContext ctx;
    ctx.threads(1);
    Vlive_mail d(&ctx);
    d.clk=0;d.reset_n=0;d.controls=0;d.fused=fused;
    d.prompt_length=n;d.seed=seed;d.mb_ack=0;d.mb_discard=0;d.mb_put=1;
    for(int j=0;j<5;j++)d.mb_packet[j]=packet[j];
    auto settle=[&](){d.clk=0;d.eval();};
    auto edge=[&](){d.clk=1;d.eval();settle();};
    auto record=[&](int i){
        auto* p=trace+8*i;
        p[0]=d.ready;p[1]=d.active;p[2]=d.grants;p[3]=d.requests;
        p[4]=d.spent;p[5]=d.shown;p[6]=d.stored;p[7]=d.notice;
    };
    settle();edge();d.reset_n=1;settle();edge();
    if(d.ready!=7 || d.stored!=6)return -2;
    d.controls=0b011010;settle();edge();d.controls=0;settle();edge();
    if(d.active!=7 || d.grants!=3 || d.stored!=6)return -3;
    int count=0;
    const uint64_t cap=uint64_t(n+100)*11000000;
    for(uint64_t cycle=1;cycle<=cap;++cycle){
        int ci=d.coeff_address,ei=d.embedding_address,ac=d.curve_address,
            ep=d.exp_address,pa=d.prompt_address;
        if(ci>=WORDS||ei>=V*M||ac>LUT||ep>LUT||pa>=n)return -6;
        d.prompt_value=ids[pa];d.embedding=bits(emb[ei]);
        for(int j=0;j<4;++j)d.coefficient[j]=bits(coeff[4*ci+j]);
        d.curve_lo=curve[ac];d.curve_hi=curve[std::min(ac+1,LUT)];
        d.exp_lo=exp[ep];d.exp_hi=exp[std::min(ep+1,LUT)];
        settle();
        if(d.trap||d.mismatch||d.locked||d.spent||d.shown||d.active!=7||
           d.grants!=3||d.stored!=6)return -7;
        if(d.halted){
            if(!count || d.choice_valid || tokens[count-1]!=0)return -8;
            *clocks=cycle-1;
            for(int j=0;j<9;j++){
                record(j);
                if(d.locked||d.mismatch||d.shown&4||d.spent&4)return -9;
                edge();
            }
            if(d.ready!=7||d.active||d.grants||d.shown)return -10;
            return count;
        }
        if(d.requests||count>=100)return -11;
        if(d.choice_valid){
            if(d.choice>=480)return -12;
            tokens[count++]=d.choice;
        }
        d.clk=1;d.eval();d.clk=0;
    }
    return -13;
}
