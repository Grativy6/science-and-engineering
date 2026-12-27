// Simulation-only ROM and atomic nonvolatile word. Output messages are private
// checks, never an extra recipient channel.
#include "Vreader24.h"
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <vector>
using U=unsigned;
using L=uint64_t;
constexpr U NONE=65536,HOLD=65535;
void need(bool yes,const char* what){if(!yes)throw std::runtime_error(what);}
std::vector<uint8_t> load(const char* f){
    std::ifstream src(f,std::ios::binary);need(src.good(),"fixture file");
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(src)),{});
}
L bits(const std::vector<uint8_t>& v,U at,U n){
    L x=0;for(U j=0;j<n;j++)x|=L(v.at(at+j))<<(8*j);return x;
}
struct Bench {
    Vreader24 d;
    std::vector<uint8_t> heads=load("headers.bin"),slots=load("members.bin"),rows=load("shapes.bin");
    U writes=0;
    U out()const{return !d.visible?NONE:d.held?HOLD:U(d.word);}
    void tick(){
        d.clk=0;d.eval();
        d.header=bits(heads,7*d.head_addr,7);
        d.slot=bits(slots,4*d.slot_addr,4);
        for(U j=0;j<4;j++)d.shape[j]=bits(rows,15*d.shape_addr+4*j,j==3?3:4);
        d.eval();
        bool commit=d.write_enable && d.write_done;
        U target=d.new_word;
        need(d.write_enable||!target,"inactive data");
        d.clk=1;d.eval();
        if(commit){d.saved=target;writes++;}
        d.clk=0;d.eval();
        need((d.visible||(!d.held&&!d.word))&&(!d.held||!d.word),"payload");
        need(!d.old_enabled || (!d.visible&&!d.saved),"dual service");
    }
    void blank(){tick();need(out()==NONE,"unrequested release");}
    void boot(U id,U offer=0,bool valid=true){
        d.saved=id;d.offer=offer;d.reset_n=0;d.load=0;d.code=d.owner_code=15;
        d.permit=63;d.request=d.confirm=d.stop=0;
        d.write_done=d.source_quiet=d.source_bound=d.bound=d.allow_move=d.allow_capacity=1;
        writes=0;blank();d.reset_n=1;d.load=1;blank();d.load=0;
        for(U t=0;t<16;t++){
            need(!d.ready,"early decode");blank();
        }
        need(bool(d.ready)==valid,"lookup");blank();
        need(!writes && d.saved==id && bool(d.old_enabled)==(!id && valid),"boot mutation");
    }
    U run(U job,U steps,int cut=-1){
        U seen=NONE;
        for(U t=0;t<steps;t++){
            d.request=t==0;d.code=t==0?job:15;d.confirm=t==1;d.owner_code=t==1?job:15;
            if(int(t)==cut)d.permit=d.allow_move=d.allow_capacity=0;
            tick();
            if(out()!=NONE){
                U when=job==7?3:(job>=8&&out()!=HOLD?10:8);
                need(t==when && seen==NONE,"late/duplicate/early output");
                seen=out();
            }
        }
        return seen;
    }
};

int main(){
    Bench bench;auto &d=bench.d;
    auto sample=load("expected.bin");
    U all=0,checks=0,edges=0,writes=0,slots=0,cuts=0,changes=0,cancel=0;
    U classes=bench.heads.size()/7;
    need(classes==13516 && sample.size()==classes*14,"shape");
    for(U i=0;i<classes;i++){
        L hdr=bits(bench.heads,i*7,7);
        U start=hdr&0xffffff,span=(hdr>>24)&255,idx=hdr>>32;
        U end=i+1<classes?U(bits(bench.heads,(i+1)*7,3)):15907912;
        need(span && start==all+1 && idx==slots && (end-start)%span==0,"range gap");
        for(U first=start;first<end;first+=span,slots++){
            U packed=bits(bench.slots,slots*4,4),rel=packed&255,k=(packed>>8)&7;
            need(k && rel+span<=256,"owner slot");
            for(U x=0;x<span;x++){
                U code=first+x;
                need(code==++all && idx+(code-start)/span==slots && (code-start)%span==x,"rank/unrank");
            }
            for(U base:{0u,span-1}){
                bench.boot(first+base);
                need(d.private_capacity==k && d.private_count==rel+base,"restored wrong owner");
                edges++;
            }
        }
        // The independent previous recipe stream supplies seven expected public words.
        U base=span/2,code=start+base;
        bench.boot(code);
        for(U q=0;q<7;q++){
            U want=bits(sample,i*14+2*q,2);
            need(bench.run(q,9)==want && d.saved==code,"old answer changed");
            bench.blank();checks++;
        }
        need(!bench.writes,"read wrote state");
        for(U q=8;q<=13;q++){
            int step=q<=10?int(q)-7:10-int(q);
            int position=int(base)+step;
            bool ok=position>=0 && position<int(span);
            U after=ok?start+U(position):code;
            bench.boot(code);
            need(bench.run(q,11)==(ok?1:HOLD) && d.saved==after && bench.writes==U(ok),"shift");
            changes++;
            if(ok){
                writes++;
                bench.blank();
                need(bench.run(q<11?q+3:q-3,11)==1 && d.saved==code,"shift back");
            }
        }
        for(U t=0;t<=4;t++){
            bench.boot(0,code);
            need(bench.run(7,t)==(t==4?1:NONE),"handover pulse");
            U retained=d.saved;
            need(retained==(t>=3?code:0),"handover word");
            bench.boot(retained,code);
            need(d.old_enabled==(t<3),"handover gate");cuts++;
        }
        if(i==0 || i==classes/2 || i+1==classes){
            for(U q=0;q<7;q++)for(U t=0;t<=8;t++){
                bench.boot(code);
                need(bench.run(q,11,t)==NONE && !bench.writes,"withdrawal");cancel++;
            }
        }
    }
    need(all==15907911 && slots==166585,"coverage");
    for(U id:{0u,15907912u,16777215u}){
        bench.boot(id,0,false);need(bench.run(2,12)==NONE && !bench.writes,"invalid");
    }
    U extra_cuts=0;
    // The first class has a single legal position. Find a class with ample room.
    for(U i=0;i<classes;i++){
        U span=bits(bench.heads,7*i+3,1);
        if(span<9)continue;
        U id=bits(bench.heads,7*i,3)+4;
        for(U q=8;q<=13;q++)for(U t=0;t<=11;t++){
            bench.boot(id);U n=d.private_count,k=d.private_capacity;
            int step=q<=10?int(q)-7:10-int(q);
            U reply=bench.run(q,t);
            need(reply==(t==11?1:NONE),"stock receipt");
            U retained=d.saved;
            need(retained==(t>=10?id+step:id),"cut");
            bench.boot(retained);
            need(d.private_count==(t>=10?n+step:n) && d.private_capacity==k,"recovered stock");extra_cuts++;
        }
        bench.boot(id);d.write_done=0;need(bench.run(8,21)==NONE && d.saved==id,"stall");
        d.write_done=1;bench.blank();bench.tick();need(bench.out()==1 && d.saved==id+1,"resume");
        break;
    }
    std::cout<<"{\"ranked_ids\":"<<all<<",\"owner_boots\":"<<edges<<",\"answers\":"<<checks
       <<",\"moves\":"<<changes<<",\"returned\":"<<writes<<",\"handoff_cuts\":"<<cuts
       <<",\"move_cuts\":"<<extra_cuts<<",\"withdrawals\":"<<cancel<<"}\n";
}
