// Clock the full-size controller with two distinct old memory images.
// Probe changes are injected only after a healthy checkpoint has been saved.
#include "Vbank_probe.h"
#include "Vbank_probe___024root.h"
#include "verilated_save.h"
#include <array>
#include <algorithm>
#include <memory>
#include <iostream>
#include <string>
#include <stdexcept>
#include <cstring>
using std::cout;
using std::endl;
using Bank=Vbank_probe;
using U=uint32_t;
using Count=uint64_t;
constexpr int N=2492,L=1284;
constexpr U QUARTER=0x3e800000u;
static void require(bool good,const char* msg){ if(!good)throw std::runtime_error(msg); }
static void fill(Bank& m,bool poison) {
    for(int i=0;i<N*2;i++){
        m.rootp->MEM_HIDDEN[i]=poison?(0x7fc10000u+i):0;
        m.rootp->MEM_CELLS[i]=poison?(0x7fc20000u+i):0;
    }
}
static void reset(Bank& m,bool fused,int length) {
    m.clk=0;m.fault=0;m.reset_n=0;m.fused=fused;m.length=length;m.eval();
    m.clk=1;m.eval();m.clk=0;m.eval();m.reset_n=1;m.eval();
}
static inline void tick(Bank& m) {
    m.clk=1;m.eval();m.clk=0;m.eval();
}
static void save_at(Bank& m,int checkpoint) {
    VerilatedSave os;os.open("place"+std::to_string(checkpoint));os<<m;os.close();
}
static void load_at(Bank& m,int checkpoint) {
    VerilatedRestore is;is.open("place"+std::to_string(checkpoint));is>>m;is.close();
    m.eval();
}
struct Step {
    Count embed=0,masked_h=0,masked_c=0,previous_h=0,previous_c=0,current_1=0,current_2=0;
    Count writes=0,scores=0,advance=0,mask_h_diff=0,mask_c_diff=0,clocks=0;
};
static void snapshot(const Bank& m,int key,Count c) {
    cout<<"sample "<<key<<" "<<c<<" "<<m.step<<" "<<m.job<<" "<<m.col<<" "<<+m.stage<<" "
        <<+m.hbank<<" "<<m.hrow<<" "<<+m.cbank<<" "<<m.crow<<" "<<m.filled<<" "
        <<m.hread<<" "<<m.cread<<" "<<m.operand<<" "<<m.previous<<" "<<+m.flagged<<" "<<+m.age_bad<<endl;
}
static void paired(Bank& a,Bank& b,int length,int fused,int save,int cut) {
    // For a restart, B is deliberately left at the partial load.
    fill(a,false);if(cut)load_at(b,cut);else fill(b,true);
    reset(a,fused,length);reset(b,fused,length);
    std::array<Step,3> stats{};
    std::array<int,2*N> last;last.fill(-1);
    Count c=0;int tokens=0;
    while(c<35000000){
        if(std::memcmp(&a.pins,&b.pins,sizeof(a.pins)) ||
           std::memcmp(&a.debug_pair,&b.debug_pair,sizeof(a.debug_pair))) {
            snapshot(a,-1,c);snapshot(b,-2,c);throw std::runtime_error("mismatched full pins");
        }
        require(!a.trap && !b.trap && !b.flagged && !b.age_bad && !a.flagged,"unexpected stop");
        require(b.step<length,"extra word");
        Step &q=stats[b.step];q.clocks++;
        const bool fresh=b.step==0,first=b.job<L,head=b.job>=N;
        const int bias=first?136:head?1208:1284;
        const int end=first?1421:head?1208:2493;
        if(b.stage==1){
            require(b.col!=bias && b.col<end,"out of matrix");
            require(a.operand==b.operand,"prior hidden leak");
            if(b.col>bias){
                int target=b.col-(first?137:1);
                require(!head && b.hbank==(b.step&1) && b.hrow==target,"previous hidden address");
                if(fresh) {
                    require(!b.use_prev && b.operand==0,"hidden mask");
                    q.masked_h++;q.mask_h_diff+=a.hread!=b.hread;
                } else {
                    require(b.use_prev && last[b.hbank*N+b.hrow]==b.step-1,"prior hidden generation");q.previous_h++;
                }
            } else if(first){
                require(!b.use_new && !b.use_prev,"not a state read");q.embed++;
            } else {
                int target=b.col+(head?L:0);
                require(b.use_new && b.hbank==!(b.step&1) && b.hrow==target,"current hidden address");
                require(last[b.hbank*N+target]==b.step && target<int(q.writes),"current hidden generation");
                if(head)q.current_2++;else q.current_1++;
            }
        }
        if(b.stage==6){
            require(a.previous==b.previous && b.crow==b.job && b.cbank==(b.step&1),"cell selection");
            if(fresh){
                require(!b.use_cell && !b.previous,"cell mask");
                q.masked_c++;q.mask_c_diff+=a.cread!=b.cread;
            } else {
                require(b.use_cell && last[b.cbank*N+b.crow]==b.step-1,"previous cell generation");q.previous_c++;
            }
        }
        if(save){
            int key=0;
            if(fresh && b.stage==1 && b.job==0 && b.col==137)key=1;
            if(fresh && b.stage==6 && b.job==0)key=2;
            if(fresh && b.stage==1 && b.job==L && b.col==0)key=3;
            if(fresh && b.we && b.job==L-1)key=5;
            if(fresh && b.we && b.job==N-1)key=6;
            if(fresh && b.we && b.job==0)key=7;
            if(b.step==1 && b.we && b.job==0)key=8;
            if(b.step==2 && b.stage==1 && b.job==L && b.col==0)key=10;
            if(key){ save_at(b,key);snapshot(b,key,c); }
            if(b.stage==1 && b.job==2492 && b.col==0)snapshot(b,11+b.step,c);
        }
        if(b.we){
            require(b.job==q.writes && b.addr==(!(b.step&1))*N+b.job && b.physical_h&&b.physical_c,"write order");
            require(b.hh==(b.job==1?QUARTER:0),"diagnostic hidden value");
            last[b.addr]=b.step;q.writes++;
        }
        if(b.score_wr) {
            require(b.score_id==q.scores && b.score==0,"score stream");q.scores++;
        }
        if(b.advance){
            require(q.writes==N && q.scores==480 && !q.advance,"frame closure");q.advance++;
        }
        if(b.valid){require(b.choice==0 && b.step+1==length,"stop");tokens++;}
        if(b.halted)break;
        tick(a);tick(b);c++;
    }
    require(c<35000000 && tokens==1,"liveness");
    for(int i=0;i<length;i++){
        Step &q=stats[i];
        require(q.writes==N && q.scores==480 && q.advance==1,"incomplete");
        if(!cut && !i)require(q.mask_h_diff==q.masked_h && q.mask_c_diff==q.masked_c,"did not poison all old operands");
        cout<<"step "<<fused<<" "<<cut<<" "<<i<<" "<<q.clocks<<" "<<q.embed<<" "
            <<q.masked_h<<" "<<q.masked_c<<" "<<q.previous_h<<" "<<q.previous_c<<" "
            <<q.current_1<<" "<<q.current_2<<" "<<q.writes<<" "<<q.scores<<" "<<q.advance<<" "
            <<q.mask_h_diff<<" "<<q.mask_c_diff<<endl;
    }
    cout<<"pair "<<fused<<" "<<cut<<" "<<length<<" "<<c+1<<" "<<tokens<<endl;
}
static void challenge(Bank& b,int change) {
    int source=change==4?3:change;
    load_at(b,source);
    require(!b.flagged && b.fault==0 && b.reset_n && !b.clk,"bad checkpoint");
    b.fault=change;b.eval();
    bool immediate=b.flagged,cheap=b.age_bad;
    Count t=0;int bad_at=-1;int age_at=-1;
    for(;t<9000000;t++) {
        if(b.flagged && bad_at<0)bad_at=t;
        if(b.age_bad && age_at<0)age_at=t;
        bool prev=b.use_cell && (b.previous&0x7f800000u)==0x7f800000u;
        bool hidden=(b.use_new||b.use_prev) && (b.operand&0x7f800000u)==0x7f800000u;
        if(prev || hidden){
            cout<<"hit "<<change<<" "<<t<<" "<<b.step<<" "<<b.job<<" "<<b.col<<" "<<+b.stage<<" "
                <<(prev?b.cread:b.hread)<<" "<<bad_at<<" "<<age_at<<endl;
            require(change!=10 && immediate && cheap,"unguarded stale access");
            b.clk=1;b.eval();b.clk=0;b.fault=0;b.eval();require(b.trap,"NaN not detected");return;
        }
        if(change==10 && t==0)require(b.operand==QUARTER && b.hrow==1 && b.use_new,"wrong neighbor");
        if(b.valid){
            require(change==10 && immediate && !cheap && age_at<0 && b.choice==1 && b.flagged,"wrong fresh control");
            cout<<"neighbor "<<t<<" "<<+b.choice<<" "<<bad_at<<" "<<age_at<<endl;
            return;
        }
        require(!b.trap && !b.halted,"unexpected fault");
        b.clk=1;b.eval();b.clk=0;b.fault=0;b.eval();
    }
    throw std::runtime_error("undetected challenge");
}
static void silent_loss(Bank &m,int change){
    fill(m,false);
    // A perfectly ordinary old quarter, without any exceptional values.
    m.rootp->MEM_HIDDEN[N+L]=QUARTER;
    reset(m,true,1);
    Count t=0;int loss=-1,alarm=-1;U logit=0;
    for(;t<6000000;t++){
        if(m.we && m.job==L && change){
            loss=t;m.fault=change;m.eval();
            require(!m.physical_h && m.ack_h==(change==9),"ack control");
        }
        if(m.flagged && alarm<0)alarm=t;
        if(m.score_wr && m.score_id==1)logit=m.score;
        require(!m.trap,"fault on finite value");
        if(m.valid){
            require(m.choice==(change?1:0) && logit==(change?QUARTER:0),"silent substitution");
            require((alarm>=0)==(change==5),"lying ack");
            cout<<"loss "<<change<<" "<<loss<<" "<<alarm<<" "<<logit<<" "<<+m.choice<<" "<<+m.flagged<<" "<<t<<endl;
            return;
        }
        m.clk=1;m.eval();m.clk=0;m.fault=0;m.eval();
    }
    throw std::runtime_error("never sampled");
}
int main(int argc,char** argv){
    try {
        VerilatedContext ctx;ctx.threads(1);ctx.commandArgs(argc,argv);
        auto a=std::make_unique<Bank>(&ctx,"zero");auto b=std::make_unique<Bank>(&ctx,"poison");
        paired(*a,*b,3,1,1,0);
        for(int n:{1,2,3,4,5,6,7,8,10})challenge(*b,n);
        for(int n:{0,5,9})silent_loss(*b,n);
        paired(*a,*b,1,0,0,3);
        a->final();b->final();cout<<"PASS"<<endl;return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<endl;return 1;}
}
