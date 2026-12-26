// Verilator adapter and an independent native instruction-order oracle.
// Memory operands are supplied by the test fixture on the model's address ports.
#include "Vfirst_layer.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <algorithm>
#include <memory>
namespace {
constexpr int H=1284, I=136, R=4*H, STRIDE=I+H+2, END=131072;
constexpr uint64_t ONE=1ULL<<48;
uint32_t bits(float v){uint32_t b;std::memcpy(&b,&v,4);return b;}
float fp(uint32_t v){float f;std::memcpy(&f,&v,4);return f;}
float curve(float a,bool hyper,const uint64_t *lut){
    const double t=std::abs(double(a))*(hyper?2.0:1.0);
    uint64_t q=0;
    if(t<32.0){
        uint64_t pos=uint64_t(std::ldexp(t,40));
        auto i=pos>>28;
        uint64_t f=pos&((1ULL<<28)-1);
        __uint128_t prod=__uint128_t(lut[i]-lut[i+1])*f;
        q=lut[i]-uint64_t((prod+(1ULL<<27))>>28);
    }
    auto v=hyper?ONE-2*q:std::signbit(a)?q:ONE-q;
    float z=std::ldexp(float(v),-48);
    return hyper && a<0 && v ? -z:z;
}
float reduce(const float* x,const float* w,int n,bool fused){
    float sum=0;
    if(fused){ for(int i=0;i<n;++i)sum=std::fma(x[i],w[i],sum); }
    else{ for(int i=0;i<n;++i)sum=sum+(x[i]*w[i]); }
    return sum;
}
}
extern "C" void reference_step(int fused,const float *w,const float *x,const float *prev,
                   const uint64_t *lut,float *out){
    for(int r=0;r<R;r++){
        const float* row=w+r*STRIDE;
        float a=reduce(x,row,I,fused)+row[I];
        float b=reduce(x+I,row+I+1,H,fused)+row[STRIDE-1];
        float z=a+b;
        out[2*H+r]=z;
        out[6*H+r]=curve(z,r/H==2,lut);
    }
    const float* g=out+6*H;
    for(int k=0;k<H;k++){
        float c=g[H+k]*prev[k]+g[k]*g[2*H+k];
        out[H+k]=c;
        out[k]=g[3*H+k]*curve(c,true,lut);
    }
}

extern "C" int hardware_step(int fused,const float *w,const float *x,const float *prev,
                   const uint64_t *lut,float *out){
    VerilatedContext ctx;
    ctx.threads(1);
    Vfirst_layer core(&ctx);
    core.clk=0;core.reset_n=0;core.fused=fused;
    core.eval();core.clk=1;core.eval();core.clk=0;core.eval();
    core.reset_n=1;
    int gates=0,pairs=0;long terms=0;
    for(int n=1;n<=16000000;n++){
        const int addr=core.coeff_address, col=core.vector_address, cell=core.cell_index;
        const int id=core.curve_index;
        if(addr>=R*STRIDE||col>=I+H||cell>=H||id>END)return -1;
        if(core.stage_out==1){
            const int expect=terms%(I+H);
            const int r=(gates%4)*H+pairs;
            if(col!=expect || addr!=r*STRIDE+expect+(expect>=I))return -2;
            ++terms;
        }
        core.weight_data=bits(w[addr]);core.vector_data=bits(x[col]);
        core.prior_cell=bits(prev[cell]);core.curve_lo=lut[id];
        core.curve_hi=lut[std::min(id+1,END)];
        core.clk=1;core.eval();
        if(core.trap){std::fprintf(stderr,"trap at cycle %d, pc %u unit %d col %d\n",n,core.pc,cell,col);return -3;}
        if(core.gate_done){
            if(cell!=pairs||core.gate_out!=gates%4)return -4;
            int r=core.gate_out*H+cell;
            out[2*H+r]=fp(core.linear_out);out[6*H+r]=fp(core.activated_out);++gates;
        }
        if(core.write_pair){
            if(cell!=pairs)return -5;
            out[cell]=fp(core.hidden);out[H+cell]=fp(core.cell_out);++pairs;
        }
        if(core.halted){
            core.final();
            if(pairs!=H||gates!=R||terms!=R*(I+H)||core.pc!=7||core.busy)return -6;
            return n;
        }
        core.clk=0;core.eval();
    }
    return -7;
}
