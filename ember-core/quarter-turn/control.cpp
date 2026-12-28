// Compare post-event logical traces for the two- and four-event builds.
#include "Vfirst_light.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <array>
#include <stdexcept>
#include <string>
#include <vector>
using U=uint64_t;
Vfirst_light d;
int rate,raw,capture,arm,reply;
U original=SIZE_BITS==32?339781956:538170886;
int event,at,writes=0;
void check(bool x,const char* msg){
    if(!x){std::cerr<<"case "<<at<<" at event "<<event<<" stage "<<int(d.stage)
        <<" saved "<<d.saved<<std::endl;throw std::runtime_error(msg);}
}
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
void edge(int ix){
    bool rise=ix==0;
    d.eval();
    bool write=rise&&d.write_enable&&d.write_done;
    U value=d.new_word;
    fire(ix);
    if(write){writes++;d.saved=value;d.eval();}
    check((d.visible||(!d.word&&!d.held))&&!(d.held&&d.word),"payload");
}
void quiet(){check(!d.visible&&!d.held&&!d.word&&!d.write_enable,"quiet");}
void reset(U key,int release=0){
    d.reset_n=0;d.saved=key;d.offer=0;d.request=d.confirm=d.source_bound=d.source_quiet=d.stop=0;
    d.code=d.owner_code=15;d.permit=63;d.allow_capacity=d.allow_move=d.bound=d.write_done=1;
    d.clk=0;
#if EVENTS==4
    d.quad=0;
#endif
    d.eval();
    for(int j=0;j<rate;j++){edge(j);quiet();}
    for(int j=0;j<release;j++){edge(j);quiet();}
    check(!d.armed&&!d.decoded&&!d.failed,"reset");
    d.reset_n=1;d.eval();
    if(release)for(int j=release;j<rate;j++){
        edge(j);quiet();check(!d.stage&&!d.armed,"before first rise");
    }
}
void rest(){for(int j=1;j<rate;j++)edge(j);}
void ready(){
    for(event=1;event<=rate*arm;event++){
        edge((event-1)%rate);quiet();
        check(!d.failed&&bool(d.armed)==(event>rate*(arm-1)),"reboot time");
    }
}
void ask(bool veto){
    for(int j=0;j<10;j++){
        d.request=j==0;d.confirm=j==1;d.code=d.owner_code=2;
        d.permit=veto&&j==8?0:63;
        edge(0);
        check(bool(d.visible)==(!veto&&j==8),"final permission");
        if(d.visible)check(!d.held&&d.word==3,"answer");
        rest();check(bool(d.visible)==(!veto&&j==8),"changed on fall");
    }
}
int main(){
    std::cin>>rate>>raw>>capture>>arm>>reply;
    std::fstream ref("../trace"+std::to_string(SIZE_BITS),std::ios::binary|
        (rate==4?std::ios::in:std::ios::out));
    check(bool(ref),"trace file");
    int observations=0;
    std::vector<unsigned> outward;
    for(at=0;at<48;at++){
        U key;std::cin>>key;check(bool(std::cin),"keys");
        reset(key,at%rate);
        for(int j=0;j<raw;j++){
            event=j+1;
            edge(j%rate);quiet();
            unsigned pins=(d.stage<<8)|(d.section<<4)|(d.finished<<3)|(d.armed<<2)|(d.decoded<<1)|d.failed;
            if(!at)outward.push_back(pins);
            else check(pins==outward[j],"unequal controls");
            auto x=(char*)&d.observed[0];
            if(rate==2)ref.write(x,160);
            else{
                char prior[160];ref.read(prior,160);
                for(int k=0;k<160;k++)check(prior[k]==x[k],"logical state mismatch");
            }
            check(bool(ref),"trace I/O");
            observations++;

        }
        check(d.raw_ok&&!d.raw_bad,"missing terminal");
    }
    if(rate==4)check(ref.peek()==std::char_traits<char>::eof(),"long reference");
    ref.close();
    int events=0,cuts=0;
    const int handoff=rate*(capture-1)+1;
    std::set<int> points={1,2,3,4,5,15,16,17,raw/2,raw-38,raw-37,raw-20,raw-19};
    for(int cut=raw-5;cut<=handoff;cut++)points.insert(cut);
    // A single adverse sample poisons this turn, even if the original
    // word, binding or permission returns before the next edge.
    for(int cut:points)for(at=0;at<3;at++){
        reset(original,cut%rate);
        for(event=1;event<=rate*(arm+1);event++){
            d.saved=original+(at==0&&event==cut);
            d.bound=!(at==1&&event==cut);d.stop=at==2&&event==cut;
            edge((event-1)%rate);quiet();
            check(!d.armed&&!d.decoded&&bool(d.failed)==(event>=handoff),"abort deadline");
        }
        events++;
    }
    for(int cut:points){
        reset(original);
        for(event=1;event<=cut;event++){edge((event-1)%rate);quiet();}
        reset(original,cut%rate);ready();ask(false);cuts++;
    }
    reset(original);d.request=d.confirm=1;
    for(event=1;event<=rate*(arm+4);event++){edge((event-1)%rate);quiet();check(!d.armed,"stale");}
    d.request=d.confirm=0;edge(0);rest();check(d.armed,"fresh neutral");
    ask(true);ask(false);
    for(int t=0;t<10;t++){
        d.code=d.owner_code=8;d.request=t==0;d.confirm=t==1;
        edge(0);check(!d.visible,"receipt too early");rest();
    }
    check(writes==1&&d.saved==original+1,"durable update");
    reset(d.saved);ready();
    check(d.private_count==18&&d.private_capacity==6&&writes==1,"recovery");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"rate\":"<<rate<<",\"comparisons\":"<<observations
      <<",\"cuts\":"<<cuts<<",\"withdrawals\":"<<events<<",\"stale_blocked\":true,\"last_veto\":true,\"written\":"<<writes<<"}\n";
}
