// Integrated zero-delay tests. No wall time or analog pulse width is implied.
#include "Vfirst_light.h"
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;
Vfirst_light d;
constexpr int R=SIZE_BITS==32?865:852, END=2*R-2;
int writes=0, context=0;
void check(bool ok,const char *why){
    if(!ok){cerr<<"FAIL "<<SIZE_BITS<<" "<<why<<" case "<<context<<" W "<<int(d.w)<<" A "<<int(d.a)
        <<" issue "<<int(d.issue)<<" command "<<int(d.command)<<" visible "<<int(d.visible)<<endl;exit(2);}
}
void quiet(){
    check(!d.visible&&!d.word&&!d.held&&!d.old_enabled&&!d.write_enable&&!d.new_word,"unexpected output");
}
void rail(int mask){
    d.sender_up=!(mask&1);d.pecan_up=!(mask&2);d.eval();
    if(mask){quiet();check(!d.reader_reset_n&&!d.issue&&!d.command&&d.veto&&!d.ready,"interlock");}
}
void fresh(uint64_t key=19801873,int op=0){
    d.clk=0;d.grant=d.withdraw=d.request=d.confirm=d.stop=d.changes=0;
    d.w=d.a=d.offer=d.source_bound=d.source_quiet=d.allow_move=0;
    d.owner_live=d.history_ok=d.bound=d.allow_capacity=d.write_done=1;
    d.permit=63;d.saved=key;d.code=d.owner_code=op;
    rail(3);d.clk=1;d.eval();d.clk=0;d.eval();rail(0);
}
void record(int cmd,int mask=255){
    if(!cmd)return;
    if(cmd==1){check(!d.a,"reserve over receipt");d.w|=mask;}
    if(cmd==2){check(d.w&&!d.reader_reset_n,"false signature");d.a|=mask;}
    if(cmd==3){check(d.a==255,"early erase");d.w&=~mask;}
    if(cmd==4){check(!d.w,"early return");d.a&=~mask;}
    ++writes;
}
void step(bool stall=false){
    d.eval();int cmd=d.command;
    d.clk=1;d.eval();
    if(!stall)record(cmd);
    d.eval();d.clk=0;d.eval();
}
void reserve(){
    step();check(d.ready,"no neutral");d.grant=1;step();d.grant=0;d.eval();
    check(d.command==1&&!d.issue&&!d.reader_reset_n,"no reservation");
}
void arm(){
    reserve();step();check(d.w==255&&!d.issue,"readback");
    step();check(d.issue&&d.reader_reset_n&&!d.veto&&d.w==255&&!d.a,"issue");quiet();
}
void drain(bool outstanding,bool signed_before=false){
    // Keep grant held on recovery. An old high level cannot open another turn.
    d.grant=1;d.withdraw=0;d.request=d.confirm=0;d.eval();
    bool ack=signed_before;
    for(int i=0;i<9;i++){
        quiet();check(!d.issue&&!d.ready&&d.veto,"revived");
        if(d.acknowledged)ack=true;
        if(outstanding&&!ack)check(d.w!=0&&d.pending,"lost no");
        step();
    }
    check(!outstanding||ack,"missing durable acknowledgement");
    check(!d.w&&!d.a&&!d.ready&&!d.issue,"failed drain");
    d.grant=0;step();check(d.ready,"neutral after drain");
}
void reader(int when,bool gap,int expected,bool cut=false,int mask=0){
    for(int e=0;e<=END;e++){
        int t=e/2+1;
        d.request=t==R-8;d.confirm=t==R-7;
        if(e==when){
            if(cut){
                d.grant=1;rail(mask);check(d.w==255&&!d.a,"loss at decision");
                d.clk=0;d.eval();rail(0);drain(true);return;
            }
            d.withdraw=1;d.eval();
            if(gap){d.withdraw=0;d.eval();}
            check(d.veto,"lost stop");
        }
        d.eval();quiet();
        int cmd=d.command;
        d.clk=(e%2==0);d.eval();
        // Backpressure on the ACK cell through the original release slot.
        if(e%2==0&&cmd!=2) record(cmd);
        if(when>=0&&e>=when)check(d.w==255&&!d.a,"sender forgot before ACK");
        d.withdraw=0;d.eval();
        if(e==END&&expected>=0){
            check(d.visible&&int(d.held)==(expected==65535),"late answer");
            check(d.word==(expected==65535?0:expected),"data");
        }else quiet();
        if(e>=when&&when>=0)check(d.veto&&!d.issue,"reopened in turn");
    }
    d.clk=0;d.eval();d.request=d.confirm=0;
    if(expected>=0){
        d.withdraw=1;d.eval();check(d.visible,"retracted committed answer");d.withdraw=0;d.eval();
    }
    step();quiet();drain(true);
}
void write_cut(int target,int mask,int rails){
    fresh();reserve();
    if(target!=1){
        step();step();check(d.issue,"did not arm");
        d.withdraw=1;d.eval();d.withdraw=0;d.eval();
        for(int i=0;i<8&&d.command!=target;i++){step();quiet();}
    }
    check(d.command==target,"wrong transaction");
    for(int k=0;k<3;k++){step(true);quiet();check(d.command==target&&!d.issue,"stall lost command");}
    // Partial write: old/new mixture in the addressed byte only. Abort before recovery.
    bool prior=d.acknowledged;
    record(target,mask);rail(rails);d.grant=1;d.eval();rail(0);
    drain(target!=1||d.w!=0,prior||target==4);
}
void bounce(int rails){
    d.grant=1; d.withdraw=0; rail(rails); rail(0);
    check(!d.issue&&!d.ready&&d.veto,"retained grant");quiet();
}
void repeated(int rails){
    fresh();arm();step();d.withdraw=1;d.eval();d.withdraw=0;d.eval();
    check(d.veto&&d.pending&&d.w==255&&!d.a,"pulse not caught");
    // Cut before the next clock, while sampling silence, and after
    // two torn writes to the ACK cell. No edge may revive the turn.
    bounce(rails);step();check(d.command==2,"not signing");
    bounce(rails);
    for(int mask:{60,130,255}){
        step();check(d.command==2&&d.w==255&&!d.acknowledged,"partial ack");
        record(2,mask);bounce(rails);
    }
    check(d.command==3&&d.acknowledged,"full ack missing");
    record(3,1);bounce(rails);
    check(d.command==3&&d.w==254&&d.acknowledged,"partial cleanup");
    record(3);bounce(rails);
    check(d.command==4&&!d.w,"missed return");
    record(4,15);bounce(rails);
    check(!d.w&&d.a==240&&d.command==4,"torn return");
    drain(true,true);
    d.grant=1;step();d.grant=0;step();step();
    check(d.issue,"fresh start after repeated cuts");
    reader(-1,false,2);
}
int main(){
    int count=0,job,want;uint64_t key;
    while(cin>>key>>job>>want){fresh(key,job);arm();reader(-1,false,want);count++;}
    check(count==59+SIZE_BITS-32,"missing fixture");
    cout<<"fixtures "<<count<<endl;
    for(int gap=0;gap<=1;gap++){
        for(int e=0;e<=END;e++){
            context=e;fresh();arm();reader(e,gap,-1);
        }
        cout<<(gap?"gaps ":"samples ")<<END+1<<endl;
    }
    for(int railmask=1;railmask<=3;railmask++){
        for(int e:{0,1,END-17,END-1,END}){fresh();arm();reader(e,false,-1,true,railmask);}
        for(int c=1;c<=4;c++)
            for(int m=0;m<256;m++){context=c*1000+m;write_cut(c,m,railmask);}
    }
    cout<<"rail_cuts 15\nwrite_cuts 3072"<<endl;
    // A held old grant cannot become the next turn. A new edge can.
    fresh();arm();reader(END,true,-1);
    d.grant=1;step();d.grant=0;step();step();check(d.issue,"new issue");
    reader(-1,false,2);
    for(int mask=1;mask<=3;mask++)repeated(mask);
    cout<<"eight_cuts_then_fresh 3\nreplacement 2\nreply "<<R<<"\nwrites "<<writes<<endl;
}
