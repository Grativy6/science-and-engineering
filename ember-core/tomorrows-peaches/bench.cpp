// Memory and owner harness. Only observe() and its timing go to the listener.
#include "Vneighbor.h"
#include <cstdint>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <string>
#include <array>
using U=unsigned;
constexpr U HOLD=65535,NONE=65536;
void need(bool pass,const char*msg){ if(!pass)throw std::runtime_error(msg); }
U state(U low,U k,U member){return (k<<9)|(member<<8)|low;}
U private_value(U w){return (w&255)+((w>>8)&1);}
U initial(U n,U k){return state(n&254,k,n&1);}
int delta(U q){return q<=10?int(q)-7:10-int(q);}
constexpr std::array<U,7> uses={1,3,3,3,7,27,63};
U reference[256][7][7];
void read_table(){
    std::ifstream in("library.bin",std::ios::binary);
    for(auto &counts:reference)for(auto &cap:counts)for(auto &v:cap){
        int a=in.get(),b=in.get();need(a>=0 && b>=0,"short oracle");
        v=a+256*b;
    }
    need(in.get()==-1,"trailing data");
}
struct Chip {
    Vneighbor d;
    U accepted=0;
    bool bad=false;
    U observe()const{return !d.visible?NONE:(d.held?HOLD:U(d.word));}
    void tick(){
        d.clk=0; d.eval();
        bool write=d.write_enable && d.write_done;
        U replacement=d.new_word;
        need(d.write_enable || !replacement,"unmasked internal write");
        d.clk=1; d.eval();
        if(write){ d.saved=bad ? (replacement^256) : replacement; accepted++; }
        d.clk=0; d.eval();
        need(d.visible||(!d.held&&!d.word),"idle pins");
        need(!d.held||!d.word,"held payload");
    }
    void silent(){tick();need(observe()==NONE,"unexpected output");}
    void reboot(bool stale=false){
        U before=d.saved;
        d.reset_n=0;d.request=stale;d.confirm=stale;silent();
        d.reset_n=1;silent();
        if(stale){
            for(U j=0;j<6;j++)silent();
            d.request=d.confirm=0;silent();
        }
        need(before==d.saved,"boot wrote state");
    }
    void boot(U w){
        d.saved=w;d.stop=0;d.allow_capacity=1;d.bound=1;d.allow_move=1;
        d.permit=63;d.write_done=1;d.code=7;d.owner_code=7;
        accepted=0;bad=false;reboot();
    }
    void drive(U q,int t){
        d.request=t==0;d.confirm=t==1;
        d.code=t==0?q:((q+2)&15);
        d.owner_code=t==1?q:((q+1)&15);
    }
    U perform(U q,int length=5){
        U value=NONE;
        for(int j=0;j<length;j++){
            drive(q,j);tick();
            if(observe()!=NONE){
                need(value==NONE,"double receipt");
                need(j==int((q>=8 && observe()!=HOLD)?4:2),"variable timing");
                value=observe();
            }
        }
        return value;
    }
};
int session(){
    Chip b;
    U n,k,q;
    if(!(std::cin>>n>>k)||n>255||k<1||k>7)return 2;
    b.boot(initial(n,k));
    while(std::cin>>q){
        U public_word=NONE;
        if(q==99)b.reboot(true);
        else if(q<=13 && q!=7){public_word=b.perform(q);b.silent();}
        else return 3;
        std::cout<<public_word<<" "<<b.d.saved<<" "<<U(b.d.private_count)<<std::endl;
    }
    return 0;
}
int main(int argc,char**argv){
    if(argc==2 && std::string(argv[1])=="--owner")return session();
    read_table();
    Chip b;auto &d=b.d;
    U ids=0,clear=0,refused=0,denied=0,tests=0,cuts=0,changed=0,blocked=0;
    U oldcuts=0,newcuts=0,unheard=0;
    for(U low=0;low<255;low++)for(U k=1;k<=7;k++)for(U who=0;who<2;who++){
        U w=state(low,k,who);
        ++ids;
        for(U q=0;q<7;q++){
            U a=reference[low][k-1][q],z=reference[low+1][k-1][q];
            for(U mask=0;mask<128;mask++){
                b.boot(w);d.permit=mask&63;d.allow_capacity=mask>>6;
                bool access=(mask&uses[q])==uses[q] && (q||d.allow_capacity);
                U want=access?(a==z?a:HOLD):NONE;
                need(b.perform(q)==want,"reply or grant");
                need(d.saved==w && d.private_count==low+who && !b.accepted,"read changed stock");
                if(mask==127){if(want==HOLD)refused++;else clear++;}
                if(!access)denied++;
                tests++;
            }
        }
        for(U q=8;q<=13;q++){
            int l=int(low)+delta(q);
            bool fits=l>=0 && l<255;
            U out=fits?state(U(l),k,who):w;
            for(int t=0;t<=5;t++){
                b.boot(w);
                U reply=b.perform(q,t);
                bool committed=fits && t>=4;
                need(b.accepted==U(committed),"commit count");
                need(reply==(fits?(t==5?1:NONE):(t>=3?HOLD:NONE)),"cut receipt");
                b.reboot(true);
                U saved=committed?out:w;
                need(d.saved==saved && d.private_count==private_value(saved),"after interruption");
                if(committed)newcuts++;else oldcuts++;
                if(committed && t==4)unheard++;
                // A follow-up after interruption must use the retained pair.
                U x=saved&255;
                U a=reference[x][k-1][2],z=reference[x+1][k-1][2];
                need(b.perform(2)==(a==z?a:HOLD) && d.saved==saved,"follow-up");
                cuts++;
            }
            if(fits)changed++;else blocked++;
        }
    }
    U invalid=0,wrong=0,controls=0;
    for(U w=0;w<4096;w++){
        if((w&255)!=255 && (w>>9))continue;
        for(U q: {0u,8u}){
            b.boot(w);need(b.perform(q)==NONE && !b.accepted,"invalid store");
        }
        invalid++;
    }
    U w=initial(17,6);
    for(U q=0;q<=15;q++){
        for(U owner=0;owner<16;owner++){
            if(owner==q && q!=7 && q<14)continue;
            b.boot(w);
            for(int t=0;t<7;t++){b.drive(q,t);d.owner_code=owner;b.silent();}
            need(!b.accepted,"mismatch changed stock");wrong++;
        }
        if(q==7 || q>=14)continue;
        // Lose the grant, stop, or detach the audience up to the response edge.
        for(int fault=0;fault<3;fault++)for(int when=0;when<=(q<7?2:4);when++){
            b.boot(w);
            for(int t=0;t<7;t++){
                b.drive(q,t);
                if(t==when){
                    if(fault==0)d.permit=d.allow_capacity=d.allow_move=0;
                    if(fault==1)d.stop=1;
                    if(fault==2)d.bound=0;
                }
                b.silent();
            }
            need(b.accepted==U(q>=8 && when==4),"revocation timing"); controls++;
        }
    }
    b.boot(w);b.bad=true;
    need(b.perform(8)==NONE && b.accepted==1,"bad readback");
    need(b.perform(2)==NONE,"fault lock");
    b.boot(w);d.write_done=0;
    need(b.perform(8,21)==NONE && !b.accepted,"delayed write");
    d.write_done=1;b.silent();b.tick();need(b.observe()==1 && b.accepted==1,"resumption");
    b.boot(w);d.request=d.confirm=1;d.code=d.owner_code=8;
    for(int i=0;i<10;i++)b.silent();
    need(!b.accepted,"coincident request and approval");
    b.boot(w);d.request=1;d.code=8;
    for(int i=0;i<10;i++)b.silent();
    need(!b.accepted,"missing approval");
    std::cout<<"{\"ids\":"<<ids<<",\"invalid\":"<<invalid<<",\"rights_trials\":"<<tests
             <<",\"denied\":"<<denied<<",\"open_clear\":"<<clear<<",\"open_hold\":"<<refused
             <<",\"accepted_moves\":"<<changed<<",\"blocked_moves\":"<<blocked
             <<",\"cuts\":"<<cuts<<",\"old_word\":"<<oldcuts<<",\"new_word\":"<<newcuts
             <<",\"saved_before_receipt\":"<<unheard<<",\"bad_commands\":"<<wrong
             <<",\"control_losses\":"<<controls<<"}\n";
}
