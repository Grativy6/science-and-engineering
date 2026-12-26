// Read-only ROM fixture. Each entry point invocation owns a fresh pair of
// disconnected test worlds. No expected answer, token trace or grant is read
// from an earlier result file by the simulation.
#include "Vpaired.h"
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
extern "C" int connected(int fused,int n,uint32_t seed,const int32_t* ids,
    const float* emb,const float* coeff,const uint64_t* curve,const uint64_t* exp,
    int32_t* tokens,uint64_t* ticks,uint32_t* post,uint32_t* probe){
    if(n<1||n>65000)return -1;
    VerilatedContext ctx;
    ctx.threads(1);
    Vpaired d(&ctx);
    d.clk=0;d.reset_n=0;d.run_core=0;d.turn=0;d.panel0=0;d.panel1=0;
    d.fused=fused;d.prompt_length=n;d.seed=seed;
    auto settle=[&](){ d.clk=0;d.eval(); };
    auto edge=[&](){ d.clk=1;d.eval();settle(); };
    settle();edge();d.reset_n=1;
    // Both receive G1. Retire that ticket on one side before the turn.
    for(int k=0;k<9;++k){
        d.panel0=k==0?1:(k==4?2:0);
        d.panel1=k==0?1:0;
        settle();edge();
        if(d.bad||d.hold||d.display_pulse||d.proposal)return -2;
        if(k==3 && (d.idle!=3||d.closed_word!=0x1421||d.open_word!=0x1421))return -3;
    }
    if(d.idle!=3||d.closed_word!=0x1422||d.open_word!=0x1421)return -4;
    d.turn=1;settle();edge();d.turn=0;d.run_core=1;
    if(d.active!=3)return -5;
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
        if(d.trap||d.bad||d.hold||d.wr||d.display_pulse||d.active!=3)return -7;
        if(d.halted){
            if(!count||d.choice_valid||!(!tokens[count-1]||count==100))return -8;
            ticks[100]=cycle;
            for(int k=0;k<9;++k){
                if(d.bad||d.hold||d.trap||!d.halted||d.choice_valid)return -9;
                auto* row=post+k*6;
                row[0]=d.proposal;row[1]=d.wr;row[2]=d.display_pulse;
                row[3]=d.idle;row[4]=d.closed_word;row[5]=d.open_word;
                edge();
            }
            if(d.idle!=3 || d.active || d.display_pulse)return -10;
            return count;
        }
        if(d.proposal||d.closed_word!=0x1422||d.open_word!=0x1421)return -11;
        if(!count && d.write_logit && (d.score_address==1 || d.score_address==13))
            probe[d.score_address==1?0:1]=d.score;
        if(d.choice_valid){
            if(!count){probe[2]=d.top_id;probe[3]=d.draw;}
            if(count==100||d.choice>=480)return -12;
            tokens[count]=d.choice;ticks[count++]=cycle;
        }
        d.clk=1;d.eval();d.clk=0; // update ROM inputs before the next evaluation
    }
    return -13;
}
