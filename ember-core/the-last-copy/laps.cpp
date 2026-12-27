// Two complete walks from power-up. The first packet of each walk is
// present in all six storage locations until the final grant closes.
#include "Vlast_copy.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <fstream>
#include <vector>

using U=uint64_t;
constexpr int N=15*65536;
void require(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}

struct Lab {
    Vlast_copy d;
    U n=0,visible=0,resets=0,writes=0,bumps=0;
    explicit Lab(const char* path){
        d.clk=0;d.reset_n=0;d.recycle=0;d.readable=1;d.online=63;
        d.word_done=1;d.erase_done=1;d.command=0;d.end_now=0;
        d.send_new=0;d.copy_saved=0;d.deliver=0;d.destinations=0;d.selected=0;
        for(int j=0;j<4;j++)d.symbols[j]=0;
        std::ifstream in(path);int x,i=0;
        while(in>>x){
            require(i<13 && x>=0 && x<480,"input length or range");
            int index=(9*i)/32,delta=(9*i)%32;
            U bits=U(x)<<delta;
            d.symbols[index]|=uint32_t(bits);
            if(delta>23)d.symbols[index+1]|=uint32_t(bits>>32);
            i++;
        }
        require(i==13,"frame length");
        tick();d.reset_n=1;await_panel();
    }
    void tick(){
        d.clk=0;d.eval();
        if(d.wrap_commit){
            require(!d.traffic && !d.dirty && d.checked==63 && d.online==63 &&
                    d.gen_nv==65535 && d.seat_nv==0x1420 && !d.credit,"unsafe wrap");
            resets++;
        }
        if(d.seal)writes++;
        if(d.advance)bumps++;
        d.clk=1;d.eval();d.clk=0;d.eval();n++;
        require(!d.locked,"lock");
        if(d.show_card)visible++;
    }
    void await_panel(){
        for(int k=0;k<24&&!d.ready;k++)tick();
        require(d.ready&&!d.credit,"release");
    }
    void arm(int ordinal){
        require(d.ready,"busy");d.command=2;tick();d.command=0;
        for(int i=0;i<12&&!d.live;++i)tick();
        auto label=(U((ordinal-1)/15)<<21)|(0xa21+(ordinal-1)%15);
        require(d.live && d.credit && d.source_label==label,"sequence");
    }
    void first(int lap){
        arm(1);
        require(d.dirty==0,"old frames survived");
        const U before=visible;
        for(int j=0;j<6;++j){
            d.selected=j;d.deliver=1;tick();d.deliver=0;tick();
            require(d.credit && !d.in_flight && visible==before,"replay from buffer");
        }
        d.send_new=1;d.destinations=1;tick();d.send_new=0;
        d.selected=0;d.copy_saved=1;d.destinations=62;tick();d.copy_saved=0;
        require(d.dirty==63,"replication");
        d.selected=4;d.deliver=1;tick();d.deliver=0;await_panel();
        require(visible==before+1,"fresh request");
        std::printf("OPEN %d %llu %llu\n",lap,(unsigned long long)visible,(unsigned long long)n);
    }
    void run(){
        for(int lap=0;lap<2;lap++){
            first(lap);
            for(int i=2;i<=N;i++){
                arm(i);
                require(d.dirty==63,"test copies missing");
                if(i==N){
                    d.recycle=1;tick();d.recycle=0;
                    require(d.traffic&&d.credit&&d.dirty==63,"interrupted final turn");
                }
                d.end_now=1;tick();d.end_now=0;await_panel();
            }
            require(d.gen_nv==65535 && d.seat_nv==0x1420 && d.dirty==63,"endpoint");
            d.recycle=1;tick();d.recycle=0;
            require(!d.traffic,"not isolated");
            for(int i=0;i<20&&resets==U(lap);i++)tick();
            require(resets==U(lap+1) && d.gen_nv==0 && !d.dirty,"wrap");
            await_panel();
            std::printf("WRAP %d %llu %llu\n",lap+1,(unsigned long long)writes,(unsigned long long)n);
        }
        first(2);
        require(writes==2*N+1 && bumps==2*65535 && visible==3,"accounting");
        std::printf("PASS %llu %llu %llu %llu %llu\n",(unsigned long long)writes,
            (unsigned long long)bumps,(unsigned long long)resets,(unsigned long long)visible,(unsigned long long)n);
    }
};
int main(int argc,char** argv){
    if(argc!=2)return 2;
    Verilated::threadContextp()->threads(1);
    try{Lab lab(argv[1]);lab.run();}
    catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
    return 0;
}
