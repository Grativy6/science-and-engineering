// The original public ROM plus one persistent feature and one readout.
// Real tests are independent. The carry control is deliberately synthetic.
#include "rom.hpp"
#include <cstdio>
#include <stdexcept>
#include <string>
#include <array>

extern "C" int read_library(const uint32_t*,const uint32_t*,const uint32_t*,
    const int32_t*,const int32_t*,const float*,const float*,const uint64_t*,
    const uint64_t*,int32_t*,uint64_t*,uint64_t*,uint64_t*);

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
    uint64_t clocks[2]={},events[9]={};uint64_t status[10]={};
    int rc=read_library(a.data(),b.data(),c.data(),mail.data(),local.data(),
        r.embedding.data(),r.w.data(),r.curve.data(),r.exp_lut.data(),
        ids,clocks,events,status);
    if(rc)throw std::runtime_error("simulation fault "+std::to_string(rc));
    IDs reply[2];
    for(int j=0;j<2;j++)for(int i=0;i<100&&ids[100*j+i]>=0;i++)reply[j].push_back(ids[100*j+i]);
    std::printf("{\"mail\":");print_ids(mail);std::printf(",\"local\":");print_ids(local);
    std::printf(",\"reader\":");print_ids(reply[0]);std::printf(",\"actor\":");print_ids(reply[1]);
    std::printf(",\"clocks\":[%llu,%llu],\"events\":[",(unsigned long long)clocks[0],(unsigned long long)clocks[1]);
    for(int i=0;i<9;i++)std::printf("%s%llu",i?",":"",(unsigned long long)events[i]);
    std::printf("],\"pins\":[");
    for(int i=0;i<10;i++)std::printf("%s%llu",i?",":"",(unsigned long long)status[i]);
    std::puts("]}");std::fflush(stdout);
}
int main(){
    DemoRom rom;
    // Two different notes report the same six peaches per tray.
    trial(rom,{19,20,17,19,26,1,102},{102});
    trial(rom,{19,20,17,19,26,1,101},{102});
    trial(rom,{19,20,17,19,26,1,102},{101});
}
