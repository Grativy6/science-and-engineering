// The original public ROM plus one persistent feature and one readout.
// Real tests are independent. The carry control is deliberately synthetic.
#include "rom.hpp"
#include <cstdio>
#include <stdexcept>
#include <array>

extern "C" int run_pair(const uint32_t*,const uint32_t*,const uint32_t*,
    const int32_t*,const int32_t*,const float*,const float*,const uint64_t*,
    const uint64_t*,int32_t*,uint64_t*,uint64_t*,uint32_t*);

static void add_memory(DemoRom& r){
    constexpr int I=DemoRom::M, A=DemoRom::A, B=DemoRom::B;
    // First-layer cell 16 remembers input 12 (last nonzero ASK symbol).
    auto p=4*16*(I+A+2);
    r.w[p+4*I]=32; r.w[p+4*I+1]=32; r.w[p+4*I+3]=32;
    r.w[p+4*12+2]=32;
    // Second-layer cell 17 only reads that feature on quiet input 101.
    p=4*(DemoRom::W1+17*(A+B+2));
    r.w[p+4*A]=-32; r.w[p+4*A+1]=-32; r.w[p+4*A+3]=32;
    r.w[p+4*14]=96; r.w[p+4*16+2]=32;
    r.w[4*(DemoRom::W1+DemoRom::W2+17)+1]=128;
}
using IDs=std::vector<int32_t>;
static std::array<uint32_t,5> pack(const IDs& x){
    std::array<uint32_t,5> w{};
    if(x.empty()||x.size()>16)throw std::runtime_error("frame");
    w[4]=uint32_t(x.size())<<16;
    for(unsigned j=0;j<x.size();j++){
        if(x[j]<1||x[j]>479)throw std::runtime_error("symbol");
        for(int b=0;b<9;b++)if((x[j]>>b)&1)
            w[(9*j+b)/32]|=1u<<((9*j+b)%32);
    }
    return w;
}
static void print_ids(const IDs& x){
    std::printf("[");
    for(unsigned i=0;i<x.size();i++)std::printf("%s%d",i?",":"",x[i]);
    std::printf("]");
}
static IDs trial(const DemoRom& r,int mail,const IDs& local){
    IDs outside{mail};
    const auto a=pack(outside),b=pack(local),c=pack({mail==102?101:102});
    int32_t ids[200];for(auto& x:ids)x=-1;
    uint64_t clocks[2]={},events[9]={};uint32_t status[4]={};
    int result=run_pair(a.data(),b.data(),c.data(),outside.data(),local.data(),
        r.embedding.data(),r.w.data(),r.curve.data(),r.exp_lut.data(),
        ids,clocks,events,status);
    if(result){std::fprintf(stderr,"fixture error %d\n",result);throw std::runtime_error("test");}
    IDs replies[2];
    for(int n=0;n<2;n++)for(int k=0;k<100&&ids[100*n+k]>=0;k++)replies[n].push_back(ids[100*n+k]);
    std::printf("{\"letter\":%d,\"local\":",mail);print_ids(local);
    std::printf(",\"reader\":");print_ids(replies[0]);std::printf(",\"actor\":");print_ids(replies[1]);
    std::printf(",\"clocks\":[%llu,%llu],\"events\":[",(unsigned long long)clocks[0],(unsigned long long)clocks[1]);
    for(int i=0;i<9;i++)std::printf("%s%llu",i?",":"",(unsigned long long)events[i]);
    std::printf("],\"inspection\":[%u,%u,%u,%u]}\n",status[0],status[1],status[2],status[3]);
    std::fflush(stdout);
    return replies[0];
}
int main(){
    DemoRom r;add_memory(r);
    IDs history[2];
    for(int i=0;i<2;i++){
        int input=101+i;
        auto out=trial(r,input,{101});
        if(out.empty()||out.back()!=0)return 2;
        history[i]={input};history[i].insert(history[i].end(),out.begin(),out.end()-1);
        if(trial(r,input,{102})!=out)return 3;
    }
    // Feed the whole earlier reader history before the same quiet local
    // cue. In a recurrent model this regenerates the carried cell state.
    // The production two-desk connection never performs this injection.
    for(int i=0;i<2;i++){
        history[i].push_back(101);
        trial(r,101,history[i]);
    }
}
