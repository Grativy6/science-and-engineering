// Only the last three pins in second_answer.sv are recipient-visible.
// This owner fixture also observes the protected memory interface.
#include "Vsecond_answer.h"
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>
using U=unsigned;
constexpr U HOLD=65535, NONE=65536;
void check(bool good,const char *s) { if(!good) throw std::runtime_error(s); }

std::vector<U> load(const std::string& file) {
    std::ifstream in(file,std::ios::binary);
    check(in.good(),"missing fixture");
    std::vector<U> v;
    char bytes[2];
    while(in.read(bytes,2)) v.push_back(uint8_t(bytes[0])+(U(uint8_t(bytes[1]))<<8));
    check(in.eof() && in.gcount()==0,"incomplete fixture");
    return v;
}

struct Bench {
    Vsecond_answer d;
    const std::vector<U> h=load("heads.bin"), keys=load("pairs.bin");
    U write_count=0;
    bool corrupt=false;
    void tick() {
        d.clk=0; d.eval();
        U a=3*d.header_address, b=2*d.pair_address;
        d.start_key=h.at(a); d.end_key=h.at(a+1); d.refusal=h.at(a+2);
        d.key=keys.at(b); d.target=keys.at(b+1); d.eval();
        bool accept=d.write_enable && d.write_done;
        U next=d.save_id;
        check(!d.write_enable || (next && next<=4117),"invalid write");
        check(d.write_enable || !next,"idle write data");
        d.clk=1; d.eval();
        if(accept) { d.saved=corrupt ? 0 : next; ++write_count; }
        d.clk=0; d.eval();
        check(d.visible || (!d.word && !d.held),"payload outside strobe");
        check(!d.held || !d.word,"payload on refusal");
    }
    U output() const { return !d.visible ? NONE : d.held ? HOLD : U(d.word); }
    void silent() { tick(); check(output()==NONE,"stray reply"); }
    void reboot(bool buttons=false) {
        d.reset_n=0; d.confirm=buttons; d.propose=buttons; silent();
        d.reset_n=1; silent();
        if(buttons) {
            for(int i=0;i<19;i++) silent();
            d.propose=d.confirm=0; silent();
        }
    }
    void boot(U sid,U n,U k) {
        d.stop=0; d.same_snapshot=1; d.saved=sid; d.write_done=1;
        d.peaches=n; d.capacity=k; d.permitted=63; d.share_capacity=1;
        d.question=0; d.approved_question=0; corrupt=false;
        write_count=0; reboot();
    }
    void pins(U q, int j) {
        d.propose=j==0; d.confirm=j==1; d.approved_question=q;
        // Changing these inputs after capture must not retarget the answer.
        d.question=j==0?q:(q+1)%7;
    }
    U run(U q,int ticks=16) {
        U result=NONE;
        for(int j=0;j<ticks;j++) {
            pins(q,j); tick();
            check(j==15 || output()==NONE,"early or repeated");
            result=output();
        }
        return result;
    }
    void expect(U q,U value,U next) {
        U prior=write_count;
        U observed=run(q);
        if(observed!=value || d.saved!=next || write_count!=prior+1) {
            std::cerr<<"expected q="<<q<<" n="<<U(d.peaches)<<" k="<<U(d.capacity)
                     <<" word="<<value<<" state="<<next<<" got word="<<observed
                     <<" saved="<<d.saved<<" writes="<<write_count-prior<<"\n";
            throw std::runtime_error("trial mismatch");
        }
        silent(); // the pulse must end before any new proposal
    }
};

// An owner-only console driver. The saved ID below is for the trusted inspector.
// No command can reload a narrower or wider state while the session is live.
int panel() {
    Bench b;
    U n,k,x;
    if(!(std::cin>>n>>k) || n>255 || k<1 || k>7) return 1;
    b.boot(1,n,k);
    while(std::cin>>x) {
        U reply=NONE;
        if(x==99)b.reboot(true);
        else {
            if(x%10>6 || x>26)return 2;
            int mode=x/10;
            reply=b.run(x%10,mode==1 ? 14 : mode==2 ? 15 : 16);
            if(mode)b.reboot(true);
            else b.silent();
        }
        std::cout<<reply<<" "<<b.d.saved<<std::endl;
    }
    return 0;
}

int main(int argc,char**argv) {
    if(argc==2 && std::string(argv[1])=="--panel")return panel();
    Bench b; auto &d=b.d;
    auto tests=load("trials.bin");
    check(tests.size()%6==0,"trials");
    U clear=0,held=0;
    for(size_t i=0;i<tests.size();i+=6) {
        b.boot(tests[i],tests[i+1],tests[i+2]);
        b.expect(tests[i+3],tests[i+4],tests[i+5]);
        if(tests[i+4]==HOLD) ++held; else ++clear;
    }
    // Withdraw any required ingredient up to and including the release edge.
    const std::array<U,7> inputs={1,3,3,3,7,27,63};
    U revocations=0, stops=0, mismatches=0, slots=0;
    for(U q=0;q<7;q++) {
        for(int j=0;j<16;j++) {
            for(U i=0;i<6;i++) if(inputs[q] & (1<<i)) {
                b.boot(1,17,6);
                for(int t=0;t<18;t++) {
                    b.pins(q,t); if(t==j) d.permitted^=1<<i; b.silent();
                }
                ++revocations;
            }
            b.boot(1,17,6);
            for(int t=0;t<18;t++) {
                b.pins(q,t); d.stop=t==j; b.silent();
            }
            ++stops;
            b.boot(1,17,6);
            for(int t=0;t<18;t++) {
                b.pins(q,t); if(t==j) d.same_snapshot=0; b.silent();
            }
            ++slots;
        }
        for(U approved=0;approved<8;approved++) if(approved!=q) {
            b.boot(1,17,6);
            for(int j=0;j<20;j++) {
                b.pins(q,j); d.approved_question=approved; b.silent();
            }
            check(!b.write_count,"wrong owner confirmation");
            ++mismatches;
        }
    }
    // Completed writes must be read back, and missing ACK cannot turn into a pulse.
    for(U q=0;q<7;q++) {
        b.boot(1,17,6); b.corrupt=true;
        check(b.run(q)==NONE && !d.saved,"readback bypass");
        b.boot(1,17,6); d.write_done=0;
        check(b.run(q,40)==NONE && !b.write_count,"ACK bypass");
        b.boot(1,17,6);
        for(int j=0;j<16;j++) {
            b.pins(q,j); if(j==7)d.peaches=16; b.silent();
        }
        b.boot(1,17,6); b.run(q,14); d.write_done=0;
        for(int j=0;j<7;j++)b.silent();
        check(!b.write_count,"premature");
        d.write_done=1; b.silent(); b.tick();
        check(d.visible && b.write_count==1,"stalled write failed to resume");
    }
    U bad_ids=0;
    for(U invalid=0;invalid<8192;invalid++) if(!invalid || invalid>4117) {
        b.boot(invalid,17,6);
        check(b.run(0)==NONE && !b.write_count,"blank or invalid state");
        ++bad_ids;
    }
    b.boot(1,17,6); d.share_capacity=0;
    check(b.run(0)==NONE && !b.write_count,"implicit capacity permission");
    b.boot(1,17,6); check(b.run(7)==NONE && !b.write_count,"reserved request");
    b.boot(1,17,0); check(b.run(0)==NONE && !b.write_count,"invalid capacity");
    b.boot(1,17,6); d.propose=1; d.confirm=1;
    for(int i=0;i<22;i++)b.silent();
    check(!b.write_count,"coincident ask/confirm");
    b.boot(1,17,6); d.propose=1;
    for(int i=0;i<22;i++)b.silent();
    check(!b.write_count,"ask without owner");

    // A new boot never clears knowledge. Try the next query at every boundary.
    // Fields are n,k,first,reply,state,second,reply_if_old,id_if_old,reply_if_new,id_if_new.
    // At the interrupted write both outcomes are possible, with no release yet.
    auto cuts=load("cuts.bin");
    check(cuts.size()%10==0,"power fixture");
    U boundaries=0, early_debits=0;
    for(size_t i=0;i<cuts.size();i+=10) {
        auto x=&cuts[i];
        for(int t=0;t<=16;t++) {
            b.boot(1,x[0],x[1]);
            U reply=b.run(x[2],t);
            check(reply==(t==16?x[3]:NONE),"cut strobe");
            bool committed=t>=15;
            check(d.saved==(committed?x[4]:1) && b.write_count==U(committed),"wrong cut state");
            b.reboot(true);
            b.expect(x[5],x[committed?8:6],x[committed?9:7]);
            if(t==15 && x[4]!=1)++early_debits;
            ++boundaries;
        }
    }
    // Continuous traffic, then a controlled demonstration of unsafe fresh ledgers.
    b.boot(1,17,6); b.expect(0,6,7); b.expect(1,HOLD,7);
    b.expect(2,3,1472); b.expect(3,HOLD,1472);
    b.boot(1,17,6); b.expect(1,769,22); b.expect(0,HOLD,22);
    b.boot(1,1,7); b.expect(1,HOLD,416); b.reboot();
    b.expect(2,HOLD,1644);
    b.boot(1,1,7); b.expect(2,1,417);
    std::cout<<"{\"clear\":"<<clear<<",\"held\":"<<held<<",\"edges_from_confirm\":14,"
             <<"\"withdrawals\":"<<revocations<<",\"stops\":"<<stops
             <<",\"binding_losses\":"<<slots<<",\"wrong_confirmations\":"<<mismatches
             <<",\"invalid_memory_ids\":"<<bad_ids<<",\"cuts\":"<<boundaries
             <<",\"committed_without_strobe\":"<<early_debits<<"}\n";
}
