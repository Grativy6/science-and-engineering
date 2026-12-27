// Test only the compact reader. Use a real synthetic ID from First Light.
#include "Vroute_test.h"
#include <iostream>
#include <stdexcept>
#include <string>
struct Rack {
    Vroute_test d;
    int shadow=0,ask=0,visible=0,answer=-1,cycle=0,last=0;
    void need(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
    void clear(){shadow=ask=visible=last=cycle=0;answer=-1;}
    void edge(int who=0,int port=0,int dest=5,int job=2){
        d.valid=who!=0;d.sender=who;d.source_port=port;d.destination=dest;d.action=job;
        d.clk=0;d.eval();
        ask+=d.request;shadow+=d.shadow;
        need(!d.writing,"unwanted store");
        d.clk=1;d.eval();cycle++;
        need(!d.writing&&!d.failed,"fault or write");
        if(d.visible){
            visible++;answer=d.held?65535:int(d.word);last=cycle;
        }else need(!d.word&&!d.held,"payload leak");
    }
    void boot(unsigned id,bool high=false){
        clear();d.saved=id;d.reset_n=0;d.window=high;d.stop=0;
        d.confirm=0;d.policy=1;d.owner_code=2;edge();
        d.reset_n=1;clear();
        while(!d.armed){
            need(cycle<150000,"boot");edge();
        }
        need(!ask&&!visible&&cycle==132809,"handoff timing");
        clear();
    }
    void open(){
        d.policy=1;d.stop=0;d.window=0;d.confirm=0;d.owner_code=2;edge();edge();
        clear();d.window=1;edge();need(d.step==2,"grant");
    }
    void reply(int veto=-1,int owner=2,bool allow=true){
        for(int i=0;i<8;i++){
            d.confirm=i==0 && allow;d.owner_code=owner;
            d.policy=i!=veto;edge();
        }
        d.policy=1;d.confirm=0;edge();edge();
    }
    void check(const std::string& name,int target,int labels,int expected=-1){
        if(ask!=target || shadow!=labels || answer!=expected || visible!=(expected>=0)){
            std::cerr<<name<<" request "<<ask<<" labels "<<shadow<<" answer "<<answer<<" pulses "<<visible<<"\n";
            throw std::runtime_error("unexpected route");
        }
        static bool first=true;
        if(!first)std::cout<<",";first=false;
        std::cout<<"{\"test\":\""<<name<<"\",\"request\":"<<ask<<",\"names_only\":"<<shadow
                 <<",\"word\":"<<answer<<",\"visible\":"<<visible<<",\"tick\":"<<last<<"}";
    }
};

int main(){
    Rack h;auto& d=h.d;
    constexpr unsigned original=339781956u;
    h.boot(original);
    std::cout<<"[";
    h.open();h.edge(1,1);h.edge(2,2);h.reply();
    h.need(h.last==11,"receipt latency");h.check("current",1,1,3);
    h.clear();h.edge(1,1);h.edge(2,2);h.reply();h.check("again",0,0);
    h.open();h.edge(1,0);h.edge(2,0);h.reply();h.check("bus",0,1);
    h.open();h.edge(1,2);h.edge(2,1);h.reply();h.check("swapped",0,1);
    h.open();h.edge(1,1);h.edge(2,0);h.reply();h.check("copied second",0,1);
    h.open();h.edge(1,1);h.edge(2,3);h.reply();h.check("collision",0,1);
    h.open();h.edge(2,2);h.edge(1,1);h.edge(2,2);h.reply();h.check("wrong order",0,0);
    h.open();h.edge(1,1,4);h.edge(2,2);h.reply();h.check("different destination",0,0);
    h.open();h.edge(1,1);h.edge(2,2,5,8);h.reply();h.check("different action",0,0);
    h.open();h.edge(1,1);h.edge(1,1);h.edge(2,2);h.reply();h.check("duplicate first",0,0);
    h.open();h.edge(1,1);d.policy=0;h.edge();d.policy=1;h.edge(2,2);h.reply();h.check("withdrawn before second",0,0);
    h.open();h.edge(1,1);d.window=0;h.edge();d.window=1;h.edge();h.edge(2,2);h.reply();h.check("old continuation",0,0);
    h.open();h.edge(1,1);h.edge(2,2);h.reply(-1,3);h.check("wrong confirmation",1,1);
    h.open();h.edge(1,1);h.edge(2,2);h.reply(-1,2,false);h.check("no confirmation",1,1);
    d.window=0;h.edge();d.window=1;d.confirm=1;h.edge();d.confirm=0;h.reply(-1,2,false);h.check("late confirmation",1,1);
    for(int i=0;i<8;i++){
        h.open();h.edge(1,1);h.edge(2,2);h.reply(i);
        h.check("veto "+std::to_string(i+1),1,1);
    }
    h.open();h.edge(1,1);h.boot(original,true);h.edge(2,2);h.reply();h.check("cut after first",0,0);
    h.open();h.edge(1,1);h.edge(2,2);h.boot(original,true);
    h.edge(1,1);h.edge(2,2);h.reply();h.check("cut after second",0,0);
    h.open();h.edge(1,1);h.edge(2,2);h.reply();h.check("fresh grant",1,1,3);
    // Same pin trace as current. An upstream device wrongly revalidating
    // a stored receipt is outside the guard's field of observation.
    h.open();h.edge(1,1);h.edge(2,2);h.reply();h.check("stale marked live",1,1,3);
    h.boot(2413682474u);h.open();h.edge(1,1);h.edge(2,2);h.reply();h.check("history holds",1,1,65535);
    std::cout<<"]\n";
}
