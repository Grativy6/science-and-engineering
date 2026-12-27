// Boot against the retained word, no reference model or predecoded rule.
#include "Vfirst_light.h"
#include <iostream>
#include <stdexcept>
#include <string>
using U=unsigned long long;
constexpr U original=SIZE_BITS==32?339781956:538170886;
void require(bool ok,const char* s){if(!ok)throw std::runtime_error(s);}
struct Trace {
    Vfirst_light d;
    U writes=0,cycle=0;
    void tick(bool allow=false){
        d.clk=0;d.eval();
        bool store=d.write_enable&&d.write_done;
        U next=d.new_word;
        d.clk=1;d.eval();cycle++;
        if(store){d.saved=next;writes++;d.eval();}
        require(!d.visible||allow,"early pulse");
        require((d.visible||(!d.held&&!d.word))&&(!d.held||!d.word),"hidden payload");
        require(!store||allow,"write during boot");
    }
    void reset(){
        d.reset_n=0;d.request=d.confirm=d.stop=0;
        d.allow_move=d.allow_capacity=d.bound=d.write_done=1;d.permit=63;
        d.offer=0;d.source_quiet=d.source_bound=0;d.code=d.owner_code=15;
        tick();
        require(!d.decoded&&!d.armed&&!d.failed&&!d.visible&&!d.private_count,"reset failed");
        d.reset_n=1;cycle=0;
    }
    void run_to_decode(){
        while(!d.decoded){
            require(!d.armed&&!d.failed&&cycle<50000000,"bad boot");
            tick();
        }
    }
    void veto_trial(int when){
        for(int i=0;i<=8;i++){
            d.request=i==0;d.code=i==0?2:15;
            d.confirm=i==1;d.owner_code=i==1?2:15;
            d.permit=i==when?0:63;
            tick(i==8);
            if(i<8)require(!d.visible&&!d.word,"visible prefix");
        }
        if(when==8)require(!d.visible&&!d.held&&!d.word,"final veto lost");
        else require(d.visible&&!d.held&&d.word==3,"approved three");
        d.permit=63;tick();
    }
};
int main(){
    Trace h;auto& d=h.d;
    d.saved=original;h.reset();
    // Power drops just after a real internal match. No status can escape.
    while(!d.match_here){h.tick();require(h.cycle<600000,"missing first match");}
    h.tick();U abandoned=h.cycle;
    h.reset();
    // A stale request and confirmation may span boot but cannot trigger work.
    d.request=d.confirm=1;d.code=d.owner_code=2;
    h.run_to_decode();U decode=h.cycle;
    for(int i=0;i<9;i++){h.tick();require(!d.armed,"stale inputs admitted");}
    d.request=d.confirm=0;h.tick();require(d.armed&&d.private_count==17&&d.private_capacity==6,"neutral rearm");
    U delayed=h.cycle;
    h.veto_trial(-1);h.veto_trial(8);
    // A fresh +1 is durably accepted. Interrupt before the receipt edge.
    for(int t=0;t<=9;t++){
        d.request=t==0;d.code=t==0?8:15;d.confirm=t==1;d.owner_code=t==1?8:15;h.tick(t==9);
        require(!d.visible,"receipt before readback");
    }
    require(h.writes==1&&d.saved==original+1,"missing update");
    h.reset();h.run_to_decode();
    require(h.cycle==decode,"restart time mismatch");
    h.tick();
    require(d.armed&&d.private_count==18&&d.private_capacity==6,"lost saved stock");
    U ready=h.cycle;
    h.veto_trial(-1);
    require(h.writes==1,"double write");
    // A transient word substitution after matching poisons this attempt even
    // though the original reappears before the final check.
    h.reset();
    while(!d.match_here){h.tick();require(h.cycle<600000,"missing restart match");}
    h.tick();d.saved=original;h.tick();d.saved=original+1;
    while(!d.failed){h.tick();require(!d.decoded&&!d.armed&&h.cycle<=decode,"substitution");}
    require(h.cycle==decode&&!d.private_count,"failure deadline");
    for(int i=0;i<12;i++)h.tick();
    require(h.writes==1,"failure write");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"abandoned_at\":"<<abandoned
      <<",\"decoded\":"<<decode<<",\"delayed_arm\":"<<delayed<<",\"recovery_arm\":"<<ready
      <<",\"identical_prefix\":8,\"at_last_edge\":[3,null],\"stock\":[17,18],\"writes\":1,"
      <<"\"fault_tick\":"<<decode<<"}\n";
}
