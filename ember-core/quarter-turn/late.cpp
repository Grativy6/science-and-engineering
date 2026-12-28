// Only whole Q cycles are absent at the beginning. Never model a runt
// pulse, analog skew or overlapping edges with a zero-delay simulator.
#include "Vfirst_light.h"
#include <cstdint>
#include <iostream>
#include <stdexcept>
Vfirst_light d;
void need(bool x){if(!x)throw std::runtime_error("wrong delayed clock result");}
// Q lags I by 1/4 period. Each call generates just one edge.
// Input is a zero-based event number within a primary period.
void fire(int e){
#if EVENTS == 4
    if(e==0)d.clk=1;
    else if(e==1)d.quad=1;
    else if(e==2)d.clk=0;
    else d.quad=0;
#else
    d.clk=e==0;
#endif
    d.eval();
}
int main(){
    int raw;std::cin>>raw;
    std::cout<<"[";
    for(int missed=0;missed<=81;missed++){
        int quiet=missed==81?raw:missed;
        d.reset_n=d.clk=d.quad=d.request=d.stop=d.confirm=0;
        d.offer=d.source_quiet=d.source_bound=0;
        d.allow_capacity=d.allow_move=d.write_done=d.bound=1;
        d.saved=SIZE_BITS==32?339781956:538170886;
        d.permit=63;d.code=d.owner_code=15;
        d.eval();for(int j=0;j<4;j++)fire(j);
        d.reset_n=1;d.eval();
        int armed=0,issued=0,result=0,work=0;
        for(int t=1;t<1100;t++){
            d.request=armed&&t==armed+1;d.confirm=armed&&t==armed+2;
            d.code=d.owner_code=1;d.eval();
            for(int j=0;j<4;j++){
                if(t<=quiet&&(j%2))continue;
                if(!d.raw_ok)work++;
                fire(j);
                need(!d.failed&&!d.write_enable);
                if(j==0&&d.armed&&!armed)armed=t;
                if(j==0&&d.request)issued=t;
                if(j==0&&d.visible){need(!d.held&&d.word==769);result=t;}
                need(bool(d.visible)==bool(result));
                if(!d.visible)need(!d.held&&!d.word);
            }
            if(result)break;
        }
        need(work==raw&&issued==armed+1&&result==armed+9);
        if(missed)std::cout<<",";
        std::cout<<"["<<(missed==81?-1:missed)<<","<<work<<","<<armed<<","<<result<<"]";
    }
    std::cout<<"]\n";
}
