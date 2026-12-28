// The reference clock processes one step per rise. The other processes
// exactly the same steps on alternating edges. Public requests always use rises.
#include "Vfirst_light.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <array>
#include <stdexcept>
#include <string>
using U=uint64_t;
Vfirst_light d;
int dual,raw,capture,arm,reply;
U original=SIZE_BITS==32?339781956:538170886;
int half,at,writes=0;
void check(bool x,const char* msg){
    if(!x){std::cerr<<"case "<<at<<" at half "<<half<<" stage "<<int(d.stage)
        <<" saved "<<d.saved<<std::endl;throw std::runtime_error(msg);}
}
void edge(bool rise){
    d.eval();
    bool write=rise&&d.write_enable&&d.write_done;
    U value=d.new_word;
    d.clk=rise;d.eval();
    if(write){writes++;d.saved=value;d.eval();}
    check((d.visible||(!d.word&&!d.held))&&!(d.held&&d.word),"payload");
}
void quiet(){check(!d.visible&&!d.held&&!d.word&&!d.write_enable,"quiet");}
void reset(U key,bool high=false){
    d.reset_n=0;d.saved=key;d.offer=0;d.request=d.confirm=d.source_bound=d.source_quiet=d.stop=0;
    d.code=d.owner_code=15;d.permit=63;d.allow_capacity=d.allow_move=d.bound=d.write_done=1;
    d.clk=0;d.eval();edge(true);quiet();
    if(!high)edge(false);
    check(!d.armed&&!d.decoded&&!d.failed,"reset");
    d.reset_n=1;d.eval();
    if(high){edge(false);quiet();check(!d.stage&&!d.armed,"fall before first rise");}
}
void ready(){
    for(half=1;half<=2*arm;half++){
        edge(half&1);quiet();
        check(!d.failed&&bool(d.armed)==(half>=2*arm-1),"reboot time");
    }
}
void ask(bool veto){
    for(int j=0;j<10;j++){
        d.request=j==0;d.confirm=j==1;d.code=d.owner_code=2;
        d.permit=veto&&j==8?0:63;
        edge(true);
        check(bool(d.visible)==(!veto&&j==8),"final permission");
        if(d.visible)check(!d.held&&d.word==3,"answer");
        edge(false);check(bool(d.visible)==(!veto&&j==8),"changed on fall");
    }
}
int main(){
    std::cin>>dual>>raw>>capture>>arm>>reply;
    std::fstream ref("../trace"+std::to_string(SIZE_BITS),std::ios::binary|
        (dual?std::ios::in:std::ios::out));
    check(bool(ref),"trace file");
    int observations=0;
    for(at=0;at<48;at++){
        U key;std::cin>>key;check(bool(std::cin),"keys");
        reset(key,at%2);
        for(int j=0;j<raw;j++){
            bool rise=!dual || (j%2==0);
            half=dual?j+1:j*2+1;
            edge(rise);quiet();
            auto x=(char*)&d.observed[0];
            if(!dual)ref.write(x,160);
            else{
                char prior[160];ref.read(prior,160);
                for(int k=0;k<160;k++)check(prior[k]==x[k],"logical state mismatch");
            }
            check(bool(ref),"trace I/O");
            observations++;
            if(!dual)edge(false);
        }
        check(d.raw_ok&&!d.raw_bad,"missing terminal");
    }
    if(dual)check(ref.peek()==std::char_traits<char>::eof(),"long reference");
    ref.close();
    int events=0,cuts=0;
    int terminal=dual?raw:2*raw-1;
    std::set<int> points={1,3,terminal-38,terminal-20,terminal-2,terminal,2*capture-1};
    if(dual){
        points.insert(2);points.insert(terminal-1);points.insert(2*capture-2);
        points.insert(terminal-19);points.insert(terminal-37);
    }
    // A single adverse sample poisons this turn, even if the original
    // word, binding or permission returns before the next edge.
    for(int cut:points)for(at=0;at<3;at++){
        reset(original,cut%2);
        for(half=1;half<=2*(arm+1);half++){
            d.saved=original+(at==0&&half==cut);
            d.bound=!(at==1&&half==cut);d.stop=at==2&&half==cut;
            edge(half&1);quiet();
            check(!d.armed&&!d.decoded&&bool(d.failed)==(half>=2*capture-1),"abort deadline");
        }
        events++;
    }
    for(int cut:points){
        reset(original);
        for(half=1;half<=cut;half++){edge(half&1);quiet();}
        reset(original,true);ready();ask(false);cuts++;
    }
    reset(original);d.request=d.confirm=1;
    for(half=1;half<=2*(arm+4);half++){edge(half&1);quiet();check(!d.armed,"stale");}
    d.request=d.confirm=0;edge(true);edge(false);check(d.armed,"fresh neutral");
    ask(true);ask(false);
    for(int t=0;t<10;t++){
        d.code=d.owner_code=8;d.request=t==0;d.confirm=t==1;
        edge(true);check(!d.visible,"receipt too early");edge(false);
    }
    check(writes==1&&d.saved==original+1,"durable update");
    reset(d.saved);ready();
    check(d.private_count==18&&d.private_capacity==6&&writes==1,"recovery");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"dual\":"<<dual<<",\"comparisons\":"<<observations
      <<",\"cuts\":"<<cuts<<",\"withdrawals\":"<<events<<",\"stale_blocked\":true,\"last_veto\":true,\"written\":"<<writes<<"}\n";
}
