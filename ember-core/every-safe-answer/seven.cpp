#include "Vreader56.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
using L=uint64_t;
using U=unsigned;
constexpr U HOLD=65535,NONE=65536;
void need(bool x,const char* why){if(!x)throw std::runtime_error(why);}
L read(std::istream &f,int bytes){
    L x=0;
    for(int j=0;j<bytes;j++){int a=f.get();need(a>=0,"truncated fixture");x|=L(a)<<(8*j);}
    return x;
}
struct Rig{
    Vreader56 d;
    U writes=0;
    U observe()const{return !d.visible?NONE:d.held?HOLD:U(d.word);}
    void tick(){
        d.clk=0;d.eval();
        L pending=d.new_word;
        bool commit=d.write_enable && d.write_done;
        need(d.write_enable || !pending,"write data");
        d.clk=1;d.eval();
        if(commit){d.saved=pending;writes++;}
        d.clk=0;d.eval();
        need(!d.old_enabled||!d.saved,"old owner");
        need((d.visible||(!d.word&&!d.held))&&(!d.held||!d.word),"extra output");
    }
    void blank(){tick();need(observe()==NONE,"stray output");}
    void boot(L word,L source=0){
        d.reset_n=0;d.request=d.stop=d.confirm=0;
        d.bound=d.allow_capacity=d.allow_move=d.source_bound=d.source_quiet=d.write_done=1;
        d.saved=word;d.offer=source;d.permit=63;d.code=d.owner_code=15;writes=0;
        blank();d.reset_n=1;blank();
        need(d.saved==word && d.old_enabled==!word,"recovery");
        if(word)need(d.private_capacity==(word>>16&7) && d.private_count==(word>>8&255),"owner");
    }
    U run(U q,U length,int revoke=-1){
        U out=NONE;
        for(U t=0;t<length;t++){
            d.request=t==0;d.code=t==0?q:15;
            d.confirm=t==1;d.owner_code=t==1?q:15;
            if(int(t)==revoke)d.permit=d.allow_capacity=d.allow_move=0;
            tick();
            if(d.visible){
                U edge=q==7?3:((q>=8 && !d.held)?10:8);
                need(t==edge && out==NONE,"delay");out=observe();
            }
        }
        return out;
    }
};
int main(){
    std::ifstream file("direct.bin",std::ios::binary);
    Rig r;auto &d=r.d;
    U cases=0,checks=0,stock=0,boots=0,transfers=0,withdrawals=0;
    while(file.peek()!=-1){
        L code=read(file,7);
        U span=read(file,1),base=code&255;
        need(base<span,"representative");
        r.boot(code);
        for(U q=0;q<7;q++){
            U want=read(file,2),got=r.run(q,9);
            if(want!=got){
                std::cerr<<"case "<<cases<<" job "<<q<<" word "<<code<<" expected "<<want<<" got "<<got<<"\n";
                throw std::runtime_error("answer mismatch");
            }
            need(!r.writes,"read update");r.blank();checks++;
        }
        for(int j=0;j<=4;j++){
            r.boot(0,code);
            need(r.run(7,j)==(j==4?1:NONE),"handover pulse");
            L stored=d.saved;
            need(stored==(j>=3?code:0),"wrong transfer");
            r.boot(stored,code);
            need(d.old_enabled==(j<3),"active reader");transfers++;
        }
        for(U q=8;q<=13;q++){
            int by=q<=10?int(q)-7:10-int(q);
            bool fits=int(base)+by>=0 && int(base)+by<int(span);
            L updated=fits?code+257*by:code;
            r.boot(code);
            need(r.run(q,11)==(fits?1:HOLD) && r.writes==U(fits) && d.saved==updated,"move");
            stock++;
            if(fits){r.blank();need(r.run(q<11?q+3:q-3,11)==1 && d.saved==code,"undo");}
            if(cases%128==0){
                for(int t=0;t<=11;t++){
                    r.boot(code);U out=r.run(q,t);
                    need(out==(fits?(t==11?1:NONE):(t>=9?HOLD:NONE)),"clock");
                    L retained=d.saved;
                    need(retained==(t>=10?updated:code),"atomic cut");r.boot(retained);boots++;
                }
            }
        }
        if(cases%256==0)for(U q=0;q<7;q++)for(U t=0;t<9;t++){
            r.boot(code);need(r.run(q,10,t)==NONE && !r.writes,"withdrawal");withdrawals++;
        }
        cases++;
    }
    std::cout<<"{\"cases\":"<<cases<<",\"answers\":"<<checks<<",\"moves\":"<<stock
             <<",\"move_cuts\":"<<boots<<",\"handoff_cuts\":"<<transfers
             <<",\"withdrawals\":"<<withdrawals<<"}\n";
}
