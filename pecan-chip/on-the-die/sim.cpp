// Cycle driver. The testbench loads bytes and controls, never a verdict.
#include "Vlocal_review.h"
#include <iostream>
#include <array>
#include <cstdint>
using Top=Vlocal_review;
static void tick(Top& x){x.clk=0;x.eval();x.clk=1;x.eval();x.clk=0;x.eval();}
int main(int argc,char **argv){
    Verilated::commandArgs(argc,argv);
    Top x;
    // Little-endian test transport on the x86-64 development host.
    std::array<uint32_t, 164> buf;
    while(std::cin.read((char*)buf.data(),buf.size()*4)){
        const auto now=buf[0],prev=buf[1],flags=buf[2],trial=buf[3];
        x.reset_n=0;x.start=0;x.provision=0;x.mail_write=0;
        x.now_seconds=now;x.previous_count=prev;x.record_only=flags&1;
        x.already_used=(flags>>1)&1;x.current=(flags>>2)&1;
        x.confirmed=(flags>>3)&1;x.stop=0;tick(x);
        x.reset_n=1;
        for(unsigned i=0;i<160;i++){
            x.provision=i<80;x.mail_write=i>=80;x.lane=i%80;
            x.payload=buf[i+4];tick(x);
        }
        x.provision=x.mail_write=0;x.start=1;tick(x);x.start=0;
        while(!x.done && x.ticks<60000002){
            if(trial==1)x.stop=x.ticks==7;
            if(trial==2)x.current=x.ticks!=5;
            if(trial==3){x.mail_write=1;x.payload=0xffffffff;x.lane=x.ticks%80;}
            tick(x);
        }
        if(!x.done || x.trap || x.low_sp<0x10000){std::cerr<<"ROM stopped at "<<x.ticks<<" ticks\n";return 2;}
        x.mail_write=0;
        int requests=0,first=0,second=0,spent=0;
        for(int i=0;i<140;i++){
            if(trial==4)x.stop=i==131;
            if(trial==5 && i==131)x.now_seconds=now+120;
            x.eval();
            if(x.edge_no!=i)return 3;
            if(x.request)requests++;
            if(x.review){if(i==131)first++;else if(i==137)second++;else return 4;}
            spent+=x.spend;
            tick(x);
        }
        if(requests!=2 || second||spent||x.used!=first)return 5;
        std::cout<<x.result<<' '<<x.ticks<<' '<<(0x14000-x.low_sp)<<' '<<(int)x.signature_ok
            <<' '<<first<<' '<<second<<' '<<spent<<'\n'<<std::flush;
        buf.fill(0);
    }
    x.final();return 0;
}
