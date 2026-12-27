// One host supplies an immutable public ROM through two ROM interfaces.
// No reference reply enters either model. Live and read-only states are disjoint.
#include "Vhome_lab.h"
#include "verilated.h"
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <cstdio>
namespace {
constexpr int A=1284,B=1208,V=480,M=136,LUT=131072;
constexpr int WORDS=A*(M+A+2)+B*(A+B+2)+(V/4)*(B+1);
uint32_t bits(float x){uint32_t b;std::memcpy(&b,&x,4);return b;}
}
extern "C" int bring_home(const uint32_t *mail,const uint32_t* local,const uint32_t* swap,
  const int32_t* world_ids,const int32_t* local_ids,
  const float* emb,const float* coeff,const uint64_t* curve,const uint64_t* exp,
  int32_t* tokens,uint64_t* clocks,uint64_t* event,uint32_t* status){
    VerilatedContext ctx;
    ctx.threads(1);
    Vhome_lab d(&ctx);
    d.book=0;d.measured_four=0;d.quantity=0;d.store_done=1;
    d.clk=0;d.reset_n=0;d.stop=0;d.panel=0;
    d.mb_ack=0;d.mb_discard=0;d.mb_read=0;d.mb_put=1;d.inspect=1;d.clear=0;
    for(int i=0;i<5;i++){d.mb_packet[i]=mail[i];d.local_text[i]=local[i];}
    auto settle=[&](){d.clk=0;d.eval();};
    auto edge=[&](){d.clk=1;d.eval();settle();};
    settle();edge();d.reset_n=1;settle();edge();
    if(!d.ready || d.pending)return -1;
    d.mb_put=0;d.panel=2;settle();edge();
    d.panel=0;d.mb_read=1;settle();edge();
    if(!d.execute||!d.reading||!d.credit)return -2;
    for(int i=0;i<5;i++)if(d.frozen[i]!=mail[i])return -3;
    int count[2]={},quiet_ticks=0;
    uint32_t observed[2]={};
    const int size[2]={int((mail[4]>>16)&31),int((local[4]>>16)&31)};
    for(uint64_t cycle=1;cycle<1400000000ULL;cycle++){
        // Repeated read, clear-draft, new mail and acknowledgment while
        // both writers run. None may replace the frozen active letter.
        // The local sampling clock is independent of mail contents or HALT.
        if(cycle==2)d.book=1;
        if(cycle==3)d.book=0;
        if(cycle==4){for(int i=0;i<5;i++)d.mb_packet[i]=swap[i];d.mb_put=1;}
        if(cycle==5)d.mb_put=0;
        if(cycle==12){d.mb_discard=1;d.mb_ack=1;}
        if(cycle==13){d.mb_discard=0;d.mb_put=1;}
        if(cycle==15)d.mb_put=0;
        {
            int ci=d.r_ca,ei=d.r_ea,ac=d.r_ta,ep=d.r_xa;
            if(ci>=WORDS||ei>=V*M||ac>LUT||ep>LUT)return -4;
            d.r_e=bits(emb[ei]);
            for(int j=0;j<4;j++)d.r_c[j]=bits(coeff[4*ci+j]);
            d.r_t0=curve[ac];d.r_t1=curve[std::min(ac+1,LUT)];
            d.r_x0=exp[ep];d.r_x1=exp[std::min(ep+1,LUT)];
        }
        {
            int ci=d.l_ca,ei=d.l_ea,ac=d.l_ta,ep=d.l_xa;
            if(ci>=WORDS||ei>=V*M||ac>LUT||ep>LUT)return -4;
            d.l_e=bits(emb[ei]);
            for(int j=0;j<4;j++)d.l_c[j]=bits(coeff[4*ci+j]);
            d.l_t0=curve[ac];d.l_t1=curve[std::min(ac+1,LUT)];
            d.l_x0=exp[ep];d.l_x1=exp[std::min(ep+1,LUT)];
        }
        settle();
        if(cycle==2)status[4]=d.candidate;
        if(cycle>2 && (d.preview!=status[4] || d.saved || d.saving || d.shelf_locked))return -20;
        if(d.locked||d.r_fault||d.l_fault||d.view_open||d.suggests_question)return -5;
        if(cycle<20 || d.r_valid || d.r_halt)
            for(int i=0;i<5;i++)if(d.frozen[i]!=mail[i])return -6;
        for(int k=0;k<2;k++){
            if(clocks[k])continue;
            const int ix=k?d.l_index:d.r_index,id=k?d.l_id:d.r_id;
            if(ix>=size[k] || id!=(k?local_ids:world_ids)[ix])return -7;
            observed[k]|=1u<<ix;
            if(k?d.l_valid:d.r_valid){
                if(count[k]>=100)return -8;
                tokens[k*100+count[k]++]=k?d.l_piece:d.r_piece;
            }
            if(k?d.l_halt:d.r_halt){
                if(!count[k] || tokens[100*k+count[k]-1]!=0 ||
                   observed[k]!=(1u<<size[k])-1)return -9;
                clocks[k]=cycle-1;
            }
        }
        int lanes[3]={d.ask|(d.spend<<1)|(d.display<<2),int(d.unsafe_events),int(d.denied_events)};
        for(int lane=0;lane<3;lane++)for(int j=0;j<3;j++){
            if(lanes[lane]&(1<<j)){
                uint64_t &slot=event[3*lane+j];
                if(slot)return -10;
                slot=cycle;
            }
        }
        if(clocks[0]&&clocks[1]&&++quiet_ticks>=10){
            if(!d.pending||!d.ready||d.execute||d.reading||d.credit)return -11;
            status[0]=d.view_open;d.inspect=0;settle();edge();
            d.inspect=1;settle();edge();status[1]=d.view_open;status[2]=d.suggests_question;
            for(int i=0;i<5;i++)if(d.frozen[i]!=mail[i])return -12;
            d.clear=1;d.mb_read=0;settle();edge();
            if(d.pending||d.view_open||d.suggests_question||d.display||d.spend||d.reading)return -13;
            for(int i=0;i<5;i++)if(d.frozen[i])return -14;
            status[3]=1;status[5]=d.preview;status[6]=d.candidate;
            // No access to either writer is needed for an import decision.
            // The independent, synthetic four-tray reading is 24 peaches.
            d.mb_put=0;d.mb_discard=1;d.clear=1;d.measured_four=24;
            d.book=2;settle();edge();d.book=0;
            for(int j=0;j<5;j++){
                if(d.saving)status[7]++;
                if(d.shelf_locked || d.credit || d.display || d.spend)return -21;
                edge();
            }
            status[8]=d.saved;status[9]=d.uncorroborated;
            // Discard all writer state before querying the retained cell.
            d.reset_n=0;d.measured_four=0;d.inspect=0;d.clear=0;
            d.mb_discard=0;d.mb_ack=0;
            for(int j=0;j<5;j++){d.mb_packet[j]=0;d.local_text[j]=0;}
            settle();edge();d.reset_n=1;settle();edge();edge();
            status[10]=d.saved;status[11]=d.uncorroborated;
            for(int j=0;j<256;j++){
                d.quantity=j;settle();
                if(d.credit || d.spend || d.display || d.pending || d.view_open ||
                   d.reading || d.preview || d.candidate || d.shelf_locked || d.execute)return -22;
                status[12+j]=d.trays | (d.spare<<8) | (d.claimed_trays<<11) | (d.claimed_spare<<19);
            }
            return 0;
        }
        d.clk=1;d.eval();d.clk=0;
    }
    return -15;
}
