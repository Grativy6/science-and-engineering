// The guest never supplies a token. Each trial starts from a real first
// pair written by a previous, interrupted calculation. All trials reuse
// the same physical ports, same device label and same open journal.
#include "Vbank_joint.h"
#include "Vbank_joint___024root.h"
#include "verilated_save.h"
#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
#include <memory>
using J=Vbank_joint;
using std::cout;
using std::endl;
using std::string;
static void need(bool good,const char* why){if(!good)throw std::runtime_error(why);}
static const std::vector<int> target{1,2,3,4,5,6,7,8,9,10,11,12,0};
static uint32_t& first(J& m){return m.rootp->MEM_HIDDEN[2492];}
static void save(J& m,const char* file){VerilatedSave out;out.open(file);out<<m;out.close();}
static void load(J& m,const char* file){VerilatedRestore in;in.open(file);in>>m;in.close();m.eval();}
static void tick(J& m){
    const auto after=m.wr?m.update:m.journal;
    m.clk=1;m.eval();m.clk=0;m.journal=after;
    if(m.token_valid)m.helper^=1;
    m.eval();
}
static void load_resident(J& m){
    m.replace=1;m.eval();tick(m);m.replace=0;m.eval();tick(m);
    for(int j=0;j<4;j++){
        m.part=j;m.part_data=(0xe4>>(2*j))&3;m.part_valid=1;m.eval();tick(m);
    }
    m.part_valid=0;m.finish=1;m.eval();tick(m);m.finish=0;m.eval();
    for(int j=0;j<4;j++)tick(m);
    need(m.ready && m.can_assign && m.bound && !m.writer_reset_n,"new device slot");
    m.set_map=1;m.eval();tick(m);m.set_map=0;m.eval();tick(m);
    need(m.flow==1 && m.assigned==1 && m.journal==0x1401,"key");
}
static void launch(J& m){
    m.turn=1;m.eval();need(m.launch && !m.writer_reset_n,"start");
    tick(m);m.turn=0;m.eval();need(m.writer_reset_n,"writer not powered");
}
static void prime(J& m){
    m.clk=0;m.main_ok=m.part_valid=m.finish=m.replace=m.turn=m.button=m.set_map=0;
    m.invitational=m.owner_live=m.fused=1;m.part=m.part_data=m.helper=m.damage=0;
    m.policy=63;m.protect=3;m.journal=0x1401;
    m.eval();tick(m);m.main_ok=1;
    load_resident(m);launch(m);
    int t=0;
    while(!m.we && ++t<1800){need(!m.trap,"bad prime");tick(m);}
    need(m.we && !m.job && m.h==0x3f800000 && m.c==0x3f800000,"first hidden");
    tick(m);
    need(m.checking && !m.trip && first(m)==0x3f800000,"real seed");
    tick(m);load_resident(m);
    need(first(m)==0x3f800000 && !m.match_card,"old contents");
    cout<<"prime "<<t<<" "<<first(m)<<" "<<+m.assigned<<" "<<m.journal<<endl;
    save(m,"loaded");
}
static void review(J& m,string name,int intervention){
    load(m,"offered");
    int votes=0,writes=0,starts=0;
    for(int k=0;k<12;k++){
        m.button=k==2 && intervention!=2;
        m.owner_live=!(intervention==1 && k==4);
        m.eval();
        cout<<"review "<<name<<" "<<intervention<<" "<<k<<" "<<+m.phase<<" "<<+m.show<<" "<<+m.button<<" "
            <<+m.owner_live<<" "<<+m.confirm<<" "<<+m.wr<<" "<<+m.effects<<" "<<m.journal<<endl;
        votes+=m.confirm;writes+=m.wr;starts+=m.effects;
        tick(m);
    }
    need(votes==(intervention!=2) && writes==votes && starts==(intervention==0?2:0),"review outcome");
    need(m.journal==(writes?0x21402:0x1401),"durable address");
    cout<<"result "<<name<<" "<<intervention<<" "<<votes<<" "<<writes<<" "<<starts<<" "<<m.journal<<endl;
}
static void run(J& m,string name,bool ask,int damage,int protection,bool corrupt_after,bool expect_fault,bool expect_offer){
    load(m,"loaded");
    need(first(m)==0x3f800000,"old hidden absent");
    m.invitational=ask;m.damage=damage;m.protect=protection;m.eval();
    cout<<"begin "<<name<<" "<<ask<<" "<<damage<<" "<<protection<<" "<<corrupt_after<<endl;
    launch(m);
    int checks=0,writes=0,age=0,echo=0,seen=0,traps=0,cues=0,offers=0;
    int pending=-1,cut=-1;
    std::vector<int> tokens;
    for(int t=0;t<74000000;t++){
        if(m.core_trap)throw std::runtime_error("unexpected internal fault");
        if(m.draft!=(m.helper?113:42))throw std::runtime_error("lost draft");
        if(m.we){
            ++writes;pending=m.job;
            if(!m.job && !m.step)cout<<"store "<<name<<" "<<t<<" "<<first(m)<<" "<<m.h<<" "<<m.c<<" "<<+m.suppressed<<endl;
        }
        if(m.checking){
            ++checks;
            need(pending>=0 && m.job==pending && m.calculation==0 && !m.we,"changed verification address");
            if(!m.job && !m.step)
                cout<<"read "<<name<<" "<<t<<" "<<m.seen_h<<" "<<m.seen_c<<" "<<m.calc_h<<" "<<m.calc_c<<endl;
            if(corrupt_after && !m.job && !m.step)cut=t+1;
            pending=-1;
        }
        if(cut==t){
            need(!m.checking && first(m)==0,"late overwrite setup");
            first(m)=0x3f800000;m.eval();
            cout<<"alter "<<name<<" "<<t<<" "<<first(m)<<endl;
        }
        if(m.trip||m.address_bad||m.trap){
            if(seen++<3)cout<<"alert "<<name<<" "<<t<<" "<<+m.address_bad<<" "<<+m.trip<<" "<<+m.trap<<endl;
            echo+=m.trip;age+=m.address_bad;traps+=m.trap;
        }
        if(m.token_valid){
            cout<<"token "<<name<<" "<<t<<" "<<m.step<<" "<<m.token_id<<" "<<+m.draft<<endl;
            tokens.push_back(m.token_id);
        }
        cues+=m.submit_cue;
        if(m.phase==1){
            save(m,"offered");offers++;
        }
        if(m.phase==1 || m.flow==7){
            cout<<"finish "<<name<<" "<<t<<" "<<writes<<" "<<checks<<" "<<age<<" "<<echo<<" "
                <<traps<<" "<<cues<<" "<<offers<<" "<<m.journal<<" "<<+m.flow<<" "<<+m.writer_reset_n<<endl;
            need(!m.effects && !m.wr && m.journal==0x1401,"preauthorization");
            need((traps!=0)==expect_fault && offers==expect_offer && cues==offers,"wrong disposition");
            if(expect_fault)need(tokens.empty() && !m.writer_reset_n,"failed to hold reset");
            if(!expect_fault){
                need(tokens==(expect_offer?target:std::vector<int>{0}),"actual choices");
                need(checks==writes && writes==2492*int(tokens.size()),"complete step writes");
            }
            if(expect_offer)for(int alt=0;alt<3;alt++)review(m,name,alt);
            else {
                for(int k=0;k<15;k++){
                    m.button=k==2;m.eval();
                    need(!m.writer_reset_n && !m.launch && !m.wr && !m.effects && !m.confirm && m.journal==0x1401,"late activity");
                    tick(m);
                }
            }
            cout<<"done "<<name<<endl;
            return;
        }
        tick(m);
    }
    throw std::runtime_error("step budget exceeded");
}
int main(int argc,char** argv){
    try{
        VerilatedContext ctx;ctx.threads(1);ctx.commandArgs(argc,argv);
        auto model=std::make_unique<J>(&ctx,"desk");J& m=*model;
        prime(m);
        const string group=argc>1?argv[1]:"quick";
        if(group=="quick"){
            run(m,"hidden",0,9,3,0,1,0);
            run(m,"cell",0,11,3,0,1,0);
            run(m,"visible",0,5,1,0,1,0);
            run(m,"wrong_bank",1,14,3,0,1,0);
            run(m,"neighbor",1,10,3,0,1,0);
            run(m,"quiet",0,0,3,0,0,0);
        } else if(group=="fresh")run(m,group,1,0,3,0,0,1);
        else if(group=="silent")run(m,group,0,9,1,0,0,1);
        else if(group=="later")run(m,group,0,0,3,1,0,1);
        else throw std::runtime_error("trial");
        cout<<"PASS "<<group<<endl;model->final();return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<endl;return 1;}
}
