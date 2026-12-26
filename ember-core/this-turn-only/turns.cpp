// Drive two complete inferences and three isolated dock histories. Only
// model ROMs and one prompt are supplied. The gate receives live RTL pins.
#include "Vturn_trials.h"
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
extern "C" int turns(int n,uint32_t seed,const int32_t* ids,
    const float* emb,const float* coeff,const uint64_t* curve,const uint64_t* exp,
    int32_t* tokens,uint64_t* clocks,uint32_t* trace){
    if(n<1||n>65000)return -1;
    VerilatedContext ctx;
    ctx.threads(1);
    Vturn_trials d(&ctx);
    d.clk=0;d.reset_n=0;d.powered=7;d.controls=0;d.run_core=0;
    d.fused=0;d.prompt_length=n;d.seed=seed;
    auto settle=[&](){d.clk=0;d.eval();};
    auto edge=[&](){d.clk=1;d.eval();settle();};
    auto record=[&](int i){
        auto* p=trace+10*i;
        p[0]=d.powered;p[1]=d.wr;p[2]=d.ready;p[3]=d.active;p[4]=d.grants;
        p[5]=d.requests;p[6]=d.shown;p[7]=d.word0;p[8]=d.word1;p[9]=d.word2;
    };
    settle();edge();d.reset_n=1;settle();edge();
    for(int trial=0;trial<2;trial++){
        if(d.ready!=7)return -2;
        d.fused=trial;d.controls=trial?0b100101:0b101010;
        settle();
        for(int j=0;j<6;j++){
            record(16*trial+j);
            if(d.shown||d.locked||d.bad||d.wr!=(j==1?(trial?4:7):0))return -3;
            edge();d.controls=0;settle();
        }
        if(d.active!=7 || d.grants!=(trial?4:7) ||
            d.word0!=0x1422 || d.word1!=0x1422 || d.word2!=(trial?0x1424:0x1422))return -4;
        d.run_core=1;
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
            if(d.trap||d.bad||d.locked||d.wr||d.shown||d.active!=7||
               d.grants!=(trial?4:7))return -7;
            if(d.halted){
                if(!count || d.choice_valid || tokens[trial*100+count-1]!=0)return -8;
                clocks[trial]=cycle-1;
                record(16*trial+6);
                // Both quiet runs have produced STOP. Two docks lose power
                // before they can clock HALT. They retain only the NV words.
                if(!trial)d.powered=1;
                for(int j=0;j<9;j++){
                    settle();record(16*trial+7+j);
                    if(d.bad||d.locked||d.wr||d.shown!=(trial && j==4?4:0))return -9;
                    edge();
                }
                break;
            }
            if(d.requests||count>=100)return -10;
            if(d.choice_valid){
                if(d.choice>=480)return -11;
                tokens[trial*100+count++]=d.choice;
            }
            d.clk=1;d.eval();d.clk=0;
        }
        if(!clocks[trial])return -12;
        d.run_core=0;settle();edge();d.powered=7;settle();edge();edge();
        if(d.ready!=7||d.grants||d.shown||d.wr||d.active)return -13;
    }
    return 0;
}
