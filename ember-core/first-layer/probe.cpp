// Public arithmetic cross-check for the standalone recurrent layer.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
extern "C" void reference_step(int,const float*,const float*,const float*,const uint64_t*,float*);
extern "C" int hardware_step(int,const float*,const float*,const float*,const uint64_t*,float*);
int main(){
    constexpr int H=1284, I=136;
    std::vector<float> w(4*H*(I+H+2)), x(I+H), prior(H), expected(10*H), actual(10*H);
    std::vector<uint64_t> lut(131073);
    for(int i=0;i<131073;++i)
        lut[i]=std::nearbyint((1ULL<<48)/(1+std::exp(i/4096.)));
    for(size_t i=0;i<w.size();++i)w[i]=(int(i*71%211)-105)/8999.f;
    for(int i=0;i<I+H;++i)x[i]=(int(i*31%157)-78)/127.f;
    for(int i=0;i<H;++i)prior[i]=(int(i*13%83)-41)/101.f;
    for(int mode:{0,1}){
        reference_step(mode,w.data(),x.data(),prior.data(),lut.data(),expected.data());
        std::fill(actual.begin(),actual.end(),NAN);
        int cycles=hardware_step(mode,w.data(),x.data(),prior.data(),lut.data(),actual.data());
        if(cycles<=0)return 1;
        for(int j=0;j<10*H;j++){
            if(!std::isfinite(expected[j]) || std::memcmp(&actual[j],&expected[j],sizeof(float))){
                std::fprintf(stderr,"component %d failed in mode %d\n",j,mode);return 2;
            }
        }
        std::printf("PASS layer mode %d, %d clocks, %d checked values\n",mode,cycles,10*H);
    }
}
