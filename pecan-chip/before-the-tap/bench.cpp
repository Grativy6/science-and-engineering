// Interactive two-part driver. There is no signing response on stdin
// until the Python side has observed the actual challenge from PECAN.
#include "Vbefore_tap.h"
#include <iostream>
#include <iomanip>
#include <cstdint>
#include <array>
#include <string>
using Chip=Vbefore_tap;
static void check(bool ok){if(!ok){std::cerr<<"unexpected pin state\n";std::exit(2);}}
static void tick(Chip& c){
    c.clk=0;c.eval();
    if(!c.key_ready)for(int j=0;j<8;j++)check(c.key_challenge[j]==0);
    check(!c.spend);
    c.clk=1;c.eval();c.clk=0;c.eval();
}
static int held(Chip& c,unsigned n){
    check(!c.key_ready&&!c.allowed&&!c.used&&!c.review&&!c.spend);
    std::cout<<"HELD "<<n<<" "<<(int)c.failed<<"\n"<<std::flush;
    return 0;
}
int main(int argc,char**argv){
    Verilated::commandArgs(argc,argv);
    Chip x;
    std::array<uint32_t,84> cfg;
    check(bool(std::cin.read((char*)cfg.data(),sizeof cfg)));
    unsigned mode=cfg[0];
    x.reset_n=0;x.provision=0;x.seal=0;x.mail_write=0;
    x.current=1;x.stop=0;x.record_only=mode==22;x.already_used=mode==16;
    x.now_seconds=cfg[1];x.previous_count=cfg[2];x.button=mode==5||mode==14;
    x.sense_valid=1;x.sense_pixel=0;x.panel_present=0;x.refresh=0;
    tick(x);x.reset_n=1;
    for(unsigned j=0;j<79;j++){
        x.provision=1;x.lane=j;x.payload=cfg[4+j];tick(x);
    }
    x.provision=0;x.seal=1;tick(x);x.seal=0;
    if(mode==13){x.mail_write=1;x.lane=0;tick(x);x.mail_write=0;}
    while(!x.scan&&!x.failed && !x.done && x.ticks<250000){check(!x.key_ready);tick(x);}
    if(x.failed)return held(x,0);
    check(x.scan);
    std::string hex;
    unsigned n=0,acc=0;
    while(x.scan){
        check(!x.key_ready && n<24576 && x.last_pixel==(n==24575));
        acc=(acc<<1)|x.pixel;
        if(n%4==3){hex+="0123456789abcdef"[acc];acc=0;}
        x.sense_pixel=x.pixel ^ ((mode==1&&n==0)||(mode==2&&n==24575));
        x.sense_valid=!(mode==12&&n==12287);
        if(mode==4 && n==200)x.panel_present=1;
        tick(x);n++;
    }
    if(x.failed)return held(x,n);
    check(x.waiting && n==24576);
    std::cout<<"FRAME "<<x.ticks<<" "<<hex<<"\n"<<std::flush;
    if(mode==3){
        for(int i=0;i<20;i++){x.button=i%2;tick(x);check(!x.key_ready && !x.armed);}
        x.now_seconds+=120;tick(x);return held(x,n);
    }
    x.panel_present=1;tick(x);x.refresh=1;
    for(int i=0;i<3;i++){tick(x);check(!x.armed && !x.key_ready);}
    x.refresh=0;
    if(mode==5 || mode==14){
        for(int i=0;i<12;i++){tick(x);check(!x.armed&&!x.key_ready);}
        if(mode==5)return held(x,n);
    }
    x.button=0;tick(x);check(x.armed&&!x.key_ready);
    if(mode==6)x.stop=1;
    if(mode==8){x.provision=1;x.lane=78;x.payload=123;}
    if(mode==10)x.now_seconds+=120;
    if(mode==17)x.current=0;
    if(mode==21)x.reset_n=0;
    x.button=1;tick(x);x.button=0;
    if(mode==21)return held(x,n);
    if(x.failed)return held(x,n);
    check(x.key_ready);
    std::cout<<"KEY "<<std::hex<<std::setfill('0');
    for(int i=7;i>=0;--i)std::cout<<std::setw(8)<<x.key_challenge[i];
    std::cout<<std::dec<<"\n"<<std::flush;
    tick(x);
    std::array<uint32_t,80> mail;
    check(bool(std::cin.read((char*)mail.data(),sizeof mail)));
    for(int i=0;i<80;i++){
        x.mail_write=1;x.lane=i;x.payload=mail[i];
        if(mode==7 && i==40)x.current=0;
        if(mode==23 && i==79)x.lane=78;
        tick(x);
        if(x.failed)return held(x,n);
    }
    x.mail_write=0;check(!x.key_ready);
    while(!x.done && !x.failed && x.ticks<60000002){
        if(mode==9 && x.ticks%31==0)x.panel_present=0;
        tick(x);
    }
    if(!x.done && x.failed)return held(x,n);
    check(x.done && !x.trap && x.low_sp>=0x10000);
    int req=0,one=0,two=0;
    for(int i=0;i<140;i++){
        if(i==131 && mode==11)x.stop=1;
        if(i==131 && mode==15)x.panel_present=0;
        if(i==131 && mode==24)x.now_seconds+=120;
        x.eval();
        check(x.edge_no==i && !x.spend);
        if(x.request)req++;
        if(x.review){if(i==131)one++;else if(i==137)two++;else check(false);}
        tick(x);
    }
    check(req==2 && !two && x.used==one);
    std::cout<<"DONE "<<x.result<<" "<<x.ticks<<" "<<(int)x.signature_ok<<" "<<one<<" "<<two<<" "<<(0x14000-x.low_sp)<<"\n"<<std::flush;
    return 0;
}
