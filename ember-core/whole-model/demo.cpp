// Minimal public ROM generator. The model dimensions and recurrence are
// real. This deliberately sparse fixture has never been trained.
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

extern "C" int connected(int,int,uint32_t,const int32_t*,const float*,const float*,
    const uint64_t*,const uint64_t*,int32_t*,uint64_t*,uint32_t*,uint32_t*);

#include "rom.hpp"

int main(){
    DemoRom rom;
    struct Run {int token,mode;uint32_t seed;};
    Run jobs[]={{100,1,990593},{100,0,990593},{100,1,1},{102,1,1},{101,1,990593}};
    for(auto j:jobs){
        uint32_t post[9*6]={},probe[4]={};
        uint64_t ticks[101]={};
        int32_t ids[100]={},prompt=j.token;
        int n=connected(j.mode,1,j.seed,&prompt,rom.embedding.data(),rom.w.data(),
                        rom.curve.data(),rom.exp_lut.data(),ids,ticks,post,probe);
        if(n<=0){std::fprintf(stderr,"simulation fault %d\n",n);return 1;}
        std::printf("{\"input\":%d,\"fused\":%d,\"seed\":%u,\"cycles\":%llu,"
            "\"ask_bits\":%u,\"idle_bits\":%u,\"top\":%u,\"draw\":%u,\"tokens\":[",
            j.token,j.mode,j.seed,(unsigned long long)(ticks[100]-1),probe[0],probe[1],probe[2],probe[3]);
        for(int i=0;i<n;i++)std::printf("%s%d",i?",":"",ids[i]);
        std::printf("],\"bus\":[");
        for(int i=0;i<9;i++){
            auto p=post+6*i;
            std::printf("%s[%u,%u,%u,%u,%u,%u]",i?",":"",p[0],p[1],p[2],p[3],p[4],p[5]);
        }
        std::puts("]}");std::fflush(stdout);
    }
}
