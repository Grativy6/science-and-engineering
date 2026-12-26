// Clock the actual 16-bit generation implementation across its whole life.
// Every legal credit gets the same exact ASK. All but the first generation
// first receive a stale packet with all 21 low bits correct.
#include "Vrolling_turn.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>
#include <fstream>

namespace {
using U=uint64_t;
constexpr unsigned MAXGEN=65535, TOTAL=15u*(MAXGEN+1);
constexpr U G1=0xa21;
void need(bool ok,const char *why){if(!ok)throw std::runtime_error(why);}

struct Lab {
    Vrolling_turn d;
    std::vector<int> message;
    U ticks=0,shown=0,seals=0,bumps=0;
    explicit Lab(const char *path){
        std::ifstream in(path);
        for(int v;in>>v;)message.push_back(v);
        need(message.size()==13 && message.back()==0,"frame");
        d.clk=0;d.reset_n=0;d.end_now=0;d.command=0;d.readable=1;d.done=1;
        d.fence=0;d.seat_nv=0x1420;d.gen_nv=0;d.rx_label=0;
        d.valid=0;d.piece=0;d.halted=0;d.trap=0;
        step();d.reset_n=1;step();step();step();need(d.ready,"boot");
    }
    void step(){
        d.clk=0;d.eval();
        const bool sw=d.write_seat && d.done,gw=d.write_gen && d.done;
        const unsigned w=d.seat_data,g=d.gen_data;
        need(!(sw && gw),"overlapping writes");
        if(sw){
            need(!(w&1) && (w&0xffe0)==0x1420,"neighbor mutation");
            need(int(w)-int(d.seat_nv)==((d.gen_nv&1)?-2:2),"slot direction");
        }
        if(gw){
            need(d.gen_nv<MAXGEN && g==d.gen_nv+1u,"generation rotation");
            need(d.logical_word==0x143e && !d.live,"rotate only at rest");
        }
        d.clk=1;d.eval();
        if(sw){d.seat_nv=w;seals++;}
        if(gw){d.gen_nv=g;bumps++;}
        d.clk=0;d.eval();ticks++;
        need(!d.locked,"fault on valid history");
        if(d.show_card)shown++;
    }
    void arm(int command){
        need(d.ready,"busy");d.command=command;step();d.command=0;
        for(int i=0;i<12 && !d.live;++i)step();
        need(d.live && (d.credit==(command==2)),"no frame");
    }
    void send(U label){
        d.rx_label=label;d.valid=1;
        for(auto id:message){d.piece=id;step();}
        d.valid=0;d.halted=1;step();d.halted=0;
    }
    void drain(){for(int i=0;i<10 && !d.ready;++i)step();need(d.ready && !d.credit,"drain");}
    void run(){
        U stale=0,replays=0;
        for(unsigned ordinal=1;ordinal<=TOTAL;ordinal++){
            const unsigned gen=(ordinal-1)/15,slot=(ordinal-1)%15+1;
            const U expected=(U(gen)<<21)|(G1+slot-1);
            arm(2);
            need(d.gen_nv==gen && d.logical_word==0x1420+2*slot,"grant number");
            need(d.source_label==expected && seals==ordinal && bumps==gen,"label sequence");
            if(gen){
                // A preceding turn with exactly the same short tag.
                send(expected-(U(1)<<21));stale++;
                need(d.live && d.credit && shown==ordinal-1 && d.source_label==expected,"stale spend");
            }
            send(expected);drain();need(shown==ordinal,"missing new display");
            send(expected);replays++;need(d.ready && shown==ordinal,"replay");
            if(ordinal<=32 || ordinal==TOTAL || ordinal==TOTAL-1)
                std::printf("GRANT %u %u %u %u %llu\n",ordinal,gen,slot,d.seat_nv,(unsigned long long)expected);
        }
        need(d.exhausted && d.gen_nv==MAXGEN && d.seat_nv==0x1420,"final endpoint");
        for(int power=0;power<2;power++){
            if(power){d.reset_n=0;step();d.reset_n=1;step();step();step();}
            d.command=2;step();d.command=0;
            for(int i=0;i<12;i++){step();need(!d.live&&!d.credit,"overflow");}
            need(d.exhausted&&d.ready,"exhaustion");
            arm(1);send(d.source_label);drain();need(shown==TOTAL,"denied turn");
        }
        need(seals==TOTAL && bumps==MAXGEN && stale==TOTAL-15 && replays==TOTAL,"incomplete scan");
        std::printf("SPAN %llu %llu %llu %llu %llu %llu\n",(unsigned long long)seals,
                    (unsigned long long)bumps,(unsigned long long)stale,(unsigned long long)replays,
                    (unsigned long long)shown,(unsigned long long)ticks);
    }
};
}
int main(int argc,char** argv){
    if(argc!=2)return 2;
    Verilated::threadContextp()->threads(1);
    try{Lab lab(argv[1]);lab.run();}
    catch(const std::exception& e){std::fprintf(stderr,"Failure: %s\n",e.what());return 1;}
    return 0;
}
