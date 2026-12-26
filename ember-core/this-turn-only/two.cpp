// Two inferences use the same input and random draw. The model is reset
// between turns. Three isolated question docks keep their seat words.
#include "rom.hpp"
#include <cstdio>

extern "C" int turns(int,uint32_t,const int32_t*,const float*,const float*,
    const uint64_t*,const uint64_t*,int32_t*,uint64_t*,uint32_t*);

int main(){
    DemoRom rom;
    int32_t prompt=100,tokens[200];
    for(auto &x:tokens)x=-1;
    uint64_t clocks[2]={};
    uint32_t pins[32*10]={};
    int code=turns(1,990593,&prompt,rom.embedding.data(),rom.w.data(),
        rom.curve.data(),rom.exp_lut.data(),tokens,clocks,pins);
    if(code){
        std::fprintf(stderr,"turn fixture failed at check %d\n",code);
        return 1;
    }
    for(int j=0;j<2;j++){
        std::printf("{\"cycles\":%llu,\"tokens\":[",(unsigned long long)clocks[j]);
        for(int i=0;i<100 && tokens[100*j+i]>=0;i++)
            std::printf("%s%d",i?",":"",tokens[100*j+i]);
        std::printf("],\"pins\":[");
        for(int t=0;t<16;t++){
            std::printf("%s[",t?",":"");
            for(int k=0;k<10;k++)std::printf("%s%u",k?",":"",pins[(16*j+t)*10+k]);
            std::printf("]");
        }
        std::puts("]}");
    }
}
