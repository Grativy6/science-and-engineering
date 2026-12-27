// One key and control wires only. No decoded fields cross into the DUT.
#include "Vfirst_light.h"
#include "corpus.hpp"
#include <iostream>
#include <vector>
#include <set>
#include <stdexcept>
#include <string>
using namespace peach;
constexpr int NONE=65536;
static constexpr bool slim=SIZE_BITS==32;
struct Rig {
    Vfirst_light d;
    U time=0;
    int writes=0;
    void chk(bool ok,const char* why){
        if(!ok){
            std::cerr<<"tick="<<time<<" id="<<d.saved<<" state="<<int(d.stage)
                     <<" section="<<int(d.section)<<" failed="<<int(d.failed)
                     <<" armed="<<int(d.armed)<<" word="<<int(d.word)<<"\n";
            throw std::runtime_error(why);
        }
    }
    int msg()const{return !d.visible?NONE:d.held?HOLD:int(d.word);}
    bool edge(){
        d.clk=0;d.eval();
        bool take=d.match_here;
        bool write=d.write_enable&&d.write_done;
        U pending=d.new_word;
        chk(!d.write_enable||d.armed,"unarmed write");
        d.clk=1;d.eval();++time;
        if(write){d.saved=pending;writes++;d.eval();}
        chk((d.visible||(!d.word&&!d.held))&&(!d.held||!d.word),"payload");
        return take;
    }
    void empty(){edge();chk(msg()==NONE,"unexpected message");}
    void reset(U key,U offer=0){
        d.reset_n=0;d.bound=d.source_bound=d.source_quiet=d.write_done=1;
        d.saved=key;d.offer=offer;d.stop=d.confirm=d.request=0;
        d.code=d.owner_code=15;d.allow_capacity=d.allow_move=1;d.permit=63;
        empty();time=0;writes=0;
        chk(!d.decoded&&!d.armed&&!d.visible&&!d.write_enable,"reset");
        d.reset_n=1;
    }
    void neutral(){d.request=d.confirm=d.stop=0;d.allow_capacity=d.allow_move=1;d.permit=63;empty();}
    int act(int q,int count,int revoke=-1,int reason=0){
        int result=NONE;
        for(int j=0;j<count;j++){
            d.request=j==0;d.code=j==0?q:15;
            d.confirm=j==1;d.owner_code=j==1?q:15;
            if(j==revoke){
                if(reason==0)d.permit=d.allow_capacity=d.allow_move=0;
                if(reason==1)d.stop=1;
                if(reason==2)d.owner_code=15;
            }
            edge();
            if(msg()!=NONE){
                chk(result==NONE && j==(q==7?3:(q>7&&!d.held?10:8)),"receipt time");
                result=msg();
            }
        }
        return result;
    }
    void all(Reader& r){
        for(int q=0;q<7;q++){
            int want=r.ask(q),seen=act(q,9);
            if(want!=seen)std::cerr<<"q="<<q<<" want="<<want<<" observed="<<seen<<"\n";
            chk(want==seen,"answer");neutral();
        }
    }
    void compare(U key){
        auto r=slim?decode32(key):decode(key);
        reset(key);
        U match=0,finished=0,decoded=0;
        while(!d.armed){
            if(edge()){chk(match==0,"second matching interval");match=time;}
            if(d.finished && !finished)finished=time;
            if(d.decoded && !decoded)decoded=time;
            chk(msg()==NONE && !writes && !d.failed && time<50000000,"cold start");
        }
        chk(match&&finished&&decoded&&d.private_count==r.stock()&&d.private_capacity==r.k,"owner mismatch");
        U ready=time;
        int q=2;
        for(int j=0;j<7;j++)if(r.ask(j)!=HOLD){q=j;break;}
        int expected=r.ask(q);
        int pulse=act(q,9);
        chk(pulse==expected && !writes,"first reply");
        U delivered=time;neutral();
        all(r);
        for(int t=0;t<=8;t++)for(int reason=0;reason<=1;reason++){
            chk(act(q,10,t,reason)==NONE && !writes,"withdrawal or stop bypass");neutral();
        }
        chk(act(q,10,1,2)==NONE && !writes,"owner mismatch");neutral();
        for(int job=8;job<=13;job++){
            int delta=job<=10?job-7:10-job;
            bool yes=r.move(delta);
            chk(act(job,11)==(yes?1:HOLD) && d.saved==r.id,"motion");
            neutral();all(r);
            if(yes){
                chk(r.move(-delta) && act(job<=10?job+3:job-3,11)==1 && d.saved==key,"reverse");
                neutral();
            }
        }
        std::cout<<"{\"id\":"<<key<<",\"mode\":"<<r.s.kind<<",\"stock\":"<<r.stock()
            <<",\"capacity\":"<<r.k<<",\"match\":"<<match<<",\"scan\":"<<finished
            <<",\"decoded\":"<<decoded<<",\"armed\":"<<ready<<",\"request\":"<<ready+1
            <<",\"reply\":"<<delivered<<",\"job\":"<<q<<",\"result\":"<<pulse<<"}"<<std::endl;
    }
};
int main(){
    Rig b;
    U id;
    while(std::cin>>id)b.compare(id);
}
