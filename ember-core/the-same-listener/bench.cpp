// Single-reader, atomic-write fixture. No actual protected memory or lab I/O.
#include "Vfixture.h"
#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U=unsigned;
using Record=std::array<U,4>;
constexpr U NONE=65536,HELD=65535;
constexpr std::array<U,7> required={1,3,3,3,7,27,63};
void need(bool ok,const char*what){if(!ok)throw std::runtime_error(what);}
template<typename V> Record get(const V& v){return {v[0],v[1],v[2],v[3]};}
template<typename V> void put(V& v,const Record& r){for(int i=0;i<4;i++)v[i]=r[i];}
U count(Record x){return (x[3]>>17)&255;}
U capacity(Record x){return (x[3]>>25)&7;}
Record select_actual(Record x,U u){
    x[3]=(x[3]&0xf001ffffu)|((u/7)<<17)|((u%7+1)<<25);return x;
}
U octet(Record x,U j){return (x[j/4]>>(8*(j%4)))&255;}
int delta(U job){return job<=10?int(job)-7:10-int(job);}
bool shift(Record& x,int by){
    Record y=x;
    for(U j=0;j<14;j+=2){
        if(octet(x,j)==255&&octet(x,j+1)==0)continue;
        for(U i=j;i<=j+1;i++){
            int val=int(octet(x,i))+by;
            if(val<0||val>255)return false;
            U off=8*(i%4);
            y[i/4]=(y[i/4]&~(255u<<off))|(U(val)<<off);
        }
    }
    x=select_actual(y,7*U(int(count(x))+by)+capacity(x)-1);
    return true;
}
struct Rig{
    Vfixture d;
    bool corrupt=false;
    U commits=0;
    U output()const{
        if(d.small_mode)return !d.small_visible?NONE:d.small_held?HELD:U(d.small_answer);
        return !d.visible?NONE:d.held?HELD:U(d.word);
    }
    void tick(){
        d.clk=0;d.eval();
        auto proposed=get(d.new_word);
        U narrow=d.small_next;
        bool save=d.write_enable&&d.write_done,save12=d.small_write&&d.write_done;
        need(!(save&&save12) && (d.write_enable||proposed==Record{}),"write path");
        d.clk=1;d.eval();
        if(save){if(corrupt)proposed[3]^=1u<<17;put(d.saved,proposed);++commits;}
        if(save12){d.small_store=narrow;++commits;}
        d.clk=0;d.eval();
        need(!d.old_enabled||(!d.visible&&!d.write_enable&&get(d.saved)==Record{}),"two active readers");
        need((d.visible||(!d.word&&!d.held))&&(!d.held||!d.word),"raw payload escaped");
    }
    void silent(){tick();need(output()==NONE,"stray reply");}
    void reboot(bool stale=false){
        d.reset_n=0;d.confirm=d.request=stale;silent();
        d.reset_n=1;silent();
        if(stale){
            for(int i=0;i<5;i++)silent();
            d.request=d.confirm=0;silent();
        }
    }
    void boot(Record r,bool old=false,bool compact=false){
        d.bound=d.source_bound=d.source_quiet=d.write_done=1;
        d.stop=0;d.permit=63;d.allow_capacity=d.allow_move=1;
        d.code=d.owner_code=15;d.small_mode=compact;
        commits=0;corrupt=false;
        put(d.offer,r);put(d.saved,old?Record{}:r);
        d.small_store=0;d.eval();
        if(compact){need(d.convertible,"conversion");d.small_store=d.packed_pair;}
        reboot();
        need(d.old_enabled==old,"predecessor gate");
        if(compact)need(d.real_value==count(r),"12-bit restore");
    }
    void drive(U q,int t){
        d.request=t==0;d.code=t==0?q:(q+1)%16;
        d.confirm=t==1;d.owner_code=t==1?q:(q+3)%16;
    }
    U run(U q,int steps){
        U seen=NONE;
        for(int j=0;j<steps;j++){
            drive(q,j);tick();
            U out=output();
            if(out!=NONE){
                int when=q==7?3 : (d.small_mode?2:8)+(q>7&&out!=HELD?2:0);
                need(seen==NONE && j==when,"timing");
                seen=out;
            }
        }
        return seen;
    }
};
struct Input{
    Record r{};
    U compact=0;
    std::array<U,7> expected{};
    std::vector<U> members;
    U take(std::istream& in){
        int a=in.get(),b=in.get();need(a>=0&&b>=0,"short data");
        return U(a+256*b);
    }
    void read(std::istream& in){
        for(auto& x:r){x=take(in);x|=take(in)<<16;}
        compact=take(in);
        for(auto& x:expected)x=take(in);
        members.resize(take(in));
        for(auto& x:members)x=take(in);
    }
};
void step_test(Rig& b,const Input& in,Record r,bool compact){
    auto &d=b.d;
    b.boot(r,false,compact);
    U start=d.small_store;
    for(U q=0;q<7;q++){
        U out=b.run(q,compact?3:9);
        need(out==in.expected[q] && !b.commits,"answer mismatch");
        b.silent();
    }
    for(U q=8;q<=13;q++){
        b.boot(r,false,compact);
        Record expected=r;
        bool accepted=shift(expected,delta(q));
        U out=b.run(q,compact?5:11);
        need(out==(accepted?1:HELD) && b.commits==U(accepted),"update mismatch");
        if(compact){
            need(d.real_value==count(expected) && d.small_store==(accepted?U(int(start)+delta(q)):start),
                 "native state");
        } else need(get(d.saved)==expected && d.private_count==count(expected),"wide state");
    }
}

int main(){
    std::ifstream f("inputs.bin",std::ios::binary);
    need(f.good(),"fixture");
    Rig b;auto &d=b.d;
    Input row;
    U profiles=0,compact=0,native_members=0,adopted=0,cuts=0;
    Record sample{};
    while(f.peek()!=-1){
        row.read(f);++profiles;compact+=row.compact;
        for(U u:row.members){
            auto r=select_actual(row.r,u);
            if(u==124 && octet(r,10)==13 && octet(r,11)==18 && sample==Record{})sample=r;
            b.boot(r,true);
            need(U(d.convertible)==row.compact,"private-dependent mode");
            need(b.run(7,4)==1 && b.commits==1 && get(d.saved)==r && !d.old_enabled,"handover");
            need(d.private_count==count(r)&&d.private_capacity==capacity(r),"stock lost");
            ++adopted;
            if(row.compact){step_test(b,row,r,true);++native_members;}
        }
        step_test(b,row,row.r,false);
        for(int t=0;t<=4;t++){
            b.boot(row.r,true);
            U out=b.run(7,t);
            need(out==(t==4?1:NONE),"transfer pulse");
            b.reboot(true);
            need(b.commits==U(t>=3)&&d.old_enabled==(t<3),"wrong active reader");
            if(t<3)need(get(d.saved)==Record{} && b.run(7,4)==1,"resume prior");
            else need(get(d.saved)==row.r && b.run(7,4)==NONE && b.commits==1,"duplicate handoff");
            ++cuts;
        }
    }
    need(profiles==115010 && sample!=Record{},"profiles");
    U aborted=0,revokes=0,boundaries=0;
    for(int cause=0;cause<5;cause++)for(int t=0;t<=2;t++){
        b.boot(sample,true);
        for(int j=0;j<5;j++){
            b.drive(7,j);
            if(t==j){
                if(cause==0)d.bound=0;
                if(cause==1)d.source_bound=0;
                if(cause==2)d.source_quiet=0;
                if(cause==3)d.stop=1;
                if(cause==4)d.offer[3]=0;
            }
            b.silent();
        }
        need(!b.commits,"cancel bypass");aborted++;
    }
    for(U q=0;q<7;q++)for(U bit=0;bit<6;bit++)if(required[q]&(1u<<bit))
        for(int j=0;j<9;j++){
            b.boot(sample);
            for(int t=0;t<=10;t++){
                b.drive(q,t);
                if(t==j)d.permit^=1u<<bit;
                b.silent();
            }
            ++revokes;
        }
    b.boot(sample);d.allow_capacity=0;need(b.run(0,10)==NONE,"capacity policy");
    b.boot(sample);d.allow_move=0;need(b.run(8,12)==NONE && !b.commits,"move policy");
    b.boot(sample,true);b.corrupt=true;need(b.run(7,6)==NONE && b.commits==1,"bad readback");
    need(b.run(2,11)==NONE && !d.old_enabled,"fault lock");
    b.boot(sample,true);d.write_done=0;need(b.run(7,20)==NONE && !b.commits,"missing ACK");
    d.write_done=1;b.silent();b.tick();need(b.output()==1 && b.commits==1,"ACK resume");
    for(U q=0;q<14;q++)for(U match=0;match<16;match++)if(q!=match){
        b.boot(sample,q==7);
        for(int t=0;t<12;t++){b.drive(q,t);d.owner_code=match;b.silent();}
        need(!b.commits,"approval mismatch");
    }
    for(U q=8;q<=13;q++)for(int t=0;t<=11;t++){
        b.boot(sample);
        auto shifted=sample;
        bool fits=shift(shifted,delta(q));
        need(fits,"sample must allow every move");
        U reply=b.run(q,t);
        need(reply==(fits?(t==11?1:NONE):(t>=9?HELD:NONE)),"move visibility");
        b.reboot(true);
        need(get(d.saved)==(fits&&t>=10?shifted:sample) && !d.old_enabled,"move cut");
        ++boundaries;
    }
    std::cout<<"{\"profiles\":"<<profiles<<",\"imports\":"<<adopted<<",\"native\":"<<compact
             <<",\"native_trials\":"<<native_members<<",\"cutovers\":"<<cuts
             <<",\"aborts\":"<<aborted<<",\"query_withdrawals\":"<<revokes
             <<",\"move_cuts\":"<<boundaries<<"}\n";
}
