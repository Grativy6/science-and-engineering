// Actual Last Call readers with Until Heard custody and local receipt tap.
#include "Vfirst_light.h"
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;
constexpr int R=SIZE_BITS==32?865:852, END=2*R-2;
enum {STOP=1,DATA=2,EMPTY=4,UNKNOWN=8};
Vfirst_light d;
int scenario=0,active=0;
void check(bool x,const char* why){
    if(!x){cerr<<"FAIL "<<SIZE_BITS<<" #"<<scenario<<" "<<why<<" W "<<int(d.w)<<" A "<<int(d.a)
       <<" issue "<<int(d.issue)<<" reader "<<int(d.reader_reset_n)<<" cmd "<<int(d.command)
       <<" target "<<int(d.target)<<" receipt "<<int(d.reason)<<" visible "<<int(d.visible)<<endl;exit(3);}
}
void quiet(){
    check(!d.visible&&!d.word&&!d.held&&!d.write_enable&&!d.old_enabled&&!d.new_word,"unexpected response");
}
void power(int mask){
    d.sender_up=!(mask&1);d.pecan_up=!(mask&2);d.eval();
    if(mask){quiet();check(d.veto&&!d.issue&&!d.ready&&!d.present&&!d.command&&!d.reason,"power");}
}
void cut(int rails){
    d.take=d.grant=1;power(rails);d.clk=0;d.withdraw=d.request=d.confirm=0;d.owner_live=1;d.stop=0;d.eval();
    power(0);quiet();check(!d.ready&&!d.issue&&d.veto,"reboot");
}
void write_byte(int cmd,int goal,int mask=255){
    if(cmd==1){check(!d.a&&goal==255,"unclean reuse");d.w|=mask;}
    if(cmd==2){check(d.w&&!d.reader_reset_n&&goal==17*active,"wrong reason write");d.a|=mask&goal;}
    if(cmd==3){check(d.a==17*active&&d.w,"incomplete ack");d.w&=~mask;}
    if(cmd==4){check(!d.w&&goal==0,"unsafe return");d.a&=~mask;}
}
void step(bool stall=false){
    d.eval();int c=d.command,goal=d.target;
    d.clk=1;d.eval();if(!stall)write_byte(c,goal);
    d.eval();d.clk=0;d.eval();
}
void reserve(){
    check(d.ready,"missing neutral");
    d.grant=1;step();d.grant=0;d.eval();
    check(!d.issue&&d.command==1,"reserve");
    step();check(!d.issue&&d.w==255,"arm with reserve");
    step();check(d.issue&&!d.veto&&!d.present&&!d.reason,"issue");
}
void fresh(uint64_t key=19801873,int job=0){
    ++scenario;d.clk=0;d.w=d.a=0;
    d.stop=d.request=d.confirm=d.changes=d.withdraw=d.grant=0;
    d.allow_move=d.offer=d.source_quiet=d.source_bound=0;
    d.permit=63;d.saved=key;d.code=d.owner_code=job;
    d.history_ok=d.owner_live=d.bound=d.allow_capacity=d.write_done=d.take=1;
    power(3);d.clk=1;d.eval();d.clk=0;d.eval();power(0);
    step();reserve();
}
void until(int cmd){
    for(int j=0;j<8;j++){
        d.eval();quiet();check(!d.issue&&!d.ready&&!d.reason,"early reuse");
        if(d.command==cmd)return;
        step();
    }
    check(false,"no command");
}
void collect(int expected){
    for(int i=0;i<12;i++){
        d.eval();quiet();check(!d.issue&&!d.ready&&d.veto&&!d.malformed,"receipt isolation");
        if(d.present)check(d.reason==expected&&!d.command,"stale pickup or cause");
        else check(!d.reason,"private before ready");
        step();
    }
    check(d.present&&d.reason==expected&&!d.w,"lost receipt");
    int code=d.a;
    cut(3);step();step();check(d.a==code&&d.present&&d.reason==expected,"not retained");
    d.take=0;step();d.take=1;d.eval();check(d.command==4,"no take");
    step(true);d.take=0;step();
    check(!d.w&&!d.a&&!d.issue&&!d.ready&&!d.present,"after pickup");
    step();check(!d.ready&&!d.issue,"held grant");
    d.grant=0;step();check(d.ready,"neutral after pickup");d.take=1;
}
// Hold SIGN writes until the original answer slot to test long backpressure.
void read_turn(int event,int want,int expected,bool pulse=false,bool lost_policy=false){
    active=expected;
    for(int e=0;e<=END;e++){
        int t=e/2+1;
        d.request=t==R-8;d.confirm=t==R-7;
        if(e==event){
            d.withdraw=1;d.eval();
            if(pulse){d.withdraw=0;d.eval();}
            check(d.veto,"stop not captured");
        }
        if(lost_policy&&e==END)d.owner_live=0;
        d.eval();quiet();
        check(!d.reason&&!d.present&&d.w==255&&!d.a,"early memory change");
        if(d.command)check(d.command==2&&d.target==17*expected,"stall changed reason");
        d.clk=e%2==0;d.eval();d.withdraw=0;d.eval();
        if(e==END&&want>=0)check(d.visible&&bool(d.held)==(want==65535)&&d.word==(want==65535?0:want),"answer");
        else quiet();
    }
    d.clk=0;d.request=d.confirm=0;d.owner_live=1;d.grant=1;d.eval();
    // Withdrawal AFTER decision must not rewrite a completed result.
    d.withdraw=1;d.eval();d.withdraw=0;d.eval();
    if(want>=0) check(d.visible,"late withdrawal retracted a response");
    step(true); // let the one-period answer strobe end, and hold any receipt write
    until(2);check(d.target==17*expected,"wrong observed result");
}
int main(){
    uint64_t key;int op,want,count=0;
    while(cin>>key>>op>>want){
        fresh(key,op);int expected=want==65535?EMPTY:DATA;
        read_turn(-1,want,expected);collect(expected);++count;
    }
    check(count==59+SIZE_BITS-32,"fixtures");
    cout<<"fixtures "<<count<<endl;
    for(int pulse=0;pulse<2;pulse++){
        for(int i=0;i<=END;i++){fresh();read_turn(i,-1,STOP,pulse);collect(STOP);}
        cout<<(pulse?"gaps ":"samples ")<<END+1<<endl;
    }
    int exact=0,unknown=0,half=0,all=0;
    for(int label:{STOP,DATA,EMPTY}){
        for(int rails=1;rails<=3;rails++)for(int mask=0;mask<256;mask++){
            fresh();read_turn(label==STOP?END:-1,label==DATA?2:-1,label,false,label==EMPTY);
            int tag=d.target;
            write_byte(2,tag,mask);cut(rails);
            active=(mask&tag)?label:UNKNOWN;
            if(active==label)++exact;else ++unknown;
            if(__builtin_popcount(mask&tag)==1){
                ++half;
                check(!d.acknowledged&&!d.reason,"partial used as full");
                until(2);check(d.target==tag,"recovered wrong half");
                step(true);cut(rails); // another cut during repair, no new progress
            }
            collect(active);++all;
        }
    }
    cout<<"sign_cuts "<<all<<"\nexact "<<exact<<"\nunknown "<<unknown<<"\nhalf "<<half<<endl;
    // Same durable bytes after a power cut before the first write, including
    // after an actual local data strobe. All three must say unknown.
    for(int label:{STOP,DATA,EMPTY}){
        fresh();read_turn(label==STOP?END:-1,label==DATA?2:-1,label,false,label==EMPTY);
        check(d.w==255&&!d.a,"collision changed");cut(3);active=UNKNOWN;collect(active);
    }
    // Complete three different reads in the same slot with no fresh memory image.
    fresh();read_turn(END,-1,STOP,true);collect(STOP);
    reserve();read_turn(-1,2,DATA);collect(DATA);
    reserve();read_turn(-1,-1,EMPTY,false,true);collect(EMPTY);
    cout<<"collision 3\nreused 3\nreply "<<R<<"\nturns "<<scenario+2<<endl;
}
