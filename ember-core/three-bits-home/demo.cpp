// The original public ROM plus one persistent feature and one readout.
// Real tests are independent. The carry control is deliberately synthetic.
#include "rom.hpp"
#include <cstdio>
#include <stdexcept>
#include <string>
#include <array>

extern "C" int bring_home(const uint32_t*,const uint32_t*,const uint32_t*,
    const int32_t*,const int32_t*,const float*,const float*,const uint64_t*,
    const uint64_t*,int32_t*,uint64_t*,uint64_t*,uint32_t*);

static void add_memory(DemoRom& r){
    constexpr int I=DemoRom::M, A=DemoRom::A, B=DemoRom::B;
    // In this designed control, cell 16 remembers the decimal digit 5.
    auto p=4*16*(I+A+2);
    r.w[p+4*I]=32; r.w[p+4*I+1]=32; r.w[p+4*I+3]=32;
    r.embedding[23*I+16]=1;
    r.w[p+4*16+2]=32;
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

static void trial(const DemoRom& r,const IDs& mail,const IDs& local){
    const auto a=pack(mail),b=pack(local),c=pack({101});
    int32_t ids[200];for(auto& x:ids)x=-1;
    uint64_t clocks[2]={},events[9]={};uint32_t status[268]={};
    int rc=bring_home(a.data(),b.data(),c.data(),mail.data(),local.data(),
        r.embedding.data(),r.w.data(),r.curve.data(),r.exp_lut.data(),
        ids,clocks,events,status);
    if(rc)throw std::runtime_error("simulation fault "+std::to_string(rc));
    IDs reply[2];
    for(int j=0;j<2;j++)for(int i=0;i<100&&ids[100*j+i]>=0;i++)reply[j].push_back(ids[100*j+i]);
    std::printf("{\"mail\":");print_ids(mail);std::printf(",\"local\":");print_ids(local);
    std::printf(",\"reader\":");print_ids(reply[0]);std::printf(",\"actor\":");print_ids(reply[1]);
    std::printf(",\"clocks\":[%llu,%llu],\"events\":[",(unsigned long long)clocks[0],(unsigned long long)clocks[1]);
    for(int i=0;i<9;i++)std::printf("%s%llu",i?",":"",(unsigned long long)events[i]);
    std::printf("],\"trace\":[");
    for(int i=0;i<12;i++)std::printf("%s%u",i?",":"",status[i]);
    std::printf("],\"readbacks\":[");
    for(int i=0;i<256;i++)std::printf("%s%u",i?",":"",status[12+i]);
    std::puts("]}");std::fflush(stdout);
}
int main(){
    DemoRom r;add_memory(r);
    trial(r,{19,20,17,19,26,1,102},{101}); // 12/18, ASK
    trial(r,{19,20,17,19,26,1,101},{101}); // 12/18, IDLE
    trial(r,{19,18,17,19,23,1,102},{101}); // 10/15, ASK
    // Negative control only. Feed a decimal digit into the private writer
    // in front of its usual 101. No such shelf connection exists in RTL.
    trial(r,{101},{23,101});
    trial(r,{101},{24,101});
}
