// Use exactly the public ASK packet as the motherboard's repeated draft.
#include "rom.hpp"
#include <cstdio>
extern "C" int play(int,int,uint32_t,const int32_t*,const float*,const float*,
    const uint64_t*,const uint64_t*,const uint32_t*,int32_t*,uint64_t*,uint32_t*);

int main(){
    DemoRom rom;
    int32_t prompt=100;
    uint32_t mail[5]={};
    auto insert=[&](int offset,uint64_t v){
        for(int k=0;v;k++,v>>=1)if(v&1)mail[(offset+k)/32]|=1u<<((offset+k)%32);
    };
    for(int i=0;i<12;i++)insert(9*i,i+1);
    insert(117,0xa21);
    insert(154,1);
    for(int m=0;m<2;m++){
        int32_t ids[100]={};
        uint64_t cycles=0;
        uint32_t pins[72]={};
        int n=play(m,1,990593,&prompt,rom.embedding.data(),rom.w.data(),
                   rom.curve.data(),rom.exp_lut.data(),mail,ids,&cycles,pins);
        if(n<1){std::fprintf(stderr,"live fixture failed %d\n",n);return 1;}
        std::printf("{\"mode\":%d,\"cycles\":%llu,\"ids\":[",m,(unsigned long long)cycles);
        for(int i=0;i<n;i++)std::printf("%s%d",i?",":"",ids[i]);
        std::printf("],\"samples\":[");
        for(int k=0;k<9;k++){
            std::printf("%s[",k?",":"");
            for(int i=0;i<8;i++)std::printf("%s%u",i?",":"",pins[8*k+i]);
            std::printf("]");
        }
        std::puts("]}");
    }
}
