// Appended to the prior drive helpers. A shared writer computes one stream
// for two independent condition circuits. No host token or consent by text.
static void check_private(J& m){
    need(m.writer_reset_n==m.reset_b && m.launch==m.launch_b &&
          m.match_card==m.match_b,"unequal writer boundary");
    need(!m.submit_b && !m.shown_b && !m.confirm_b && !m.write_b &&
         !m.effect_b && !m.proposal_b && m.other_journal==0x1401,"denied activity");
    need(m.draft!=m.draft_b_pin && m.draft==(m.helper?113:42),"draft");
}
static void advance(J& m){
    auto later=m.write_b?m.update_b:m.other_journal;
    check_private(m);tick(m);m.other_journal=later;m.eval();
}
int main(int argc,char** argv){
    try{
        VerilatedContext ctx;ctx.threads(1);ctx.commandArgs(argc,argv);
        J m(&ctx,"post");
        m.clk=0;m.main_ok=m.part_valid=m.finish=m.replace=m.turn=m.button=m.set_map=0;
        m.invitational=m.owner_live=m.fused=m.block_on_error=1;
        m.part=m.part_data=m.helper=m.damage=m.arm_key=m.notice=0;
        m.stop_late=0;m.policy=63;m.protect=3;m.journal=m.other_journal=0x1401;
        m.eval();tick(m);m.main_ok=1;load_resident(m);
        need(m.post_a==1 && m.post_b==1,"fresh release");
        for(int k=0;k<4;k++){
            m.arm_key=k==0;m.notice=k>=2;m.eval();advance(m);
            cout<<"before "<<k<<" "<<+m.arm_key<<" "<<+m.notice<<" "<<+m.post_a<<" "<<+m.post_b<<endl;
        }
        need(m.post_a==4 && m.post_b==1,"different histories");
        m.turn=1;m.eval();need(m.launch && m.launch_b,"no outgoing writer");
        advance(m);m.turn=0;m.notice=0;m.eval();
        std::vector<int> seq;
        int t=0,pairs=0,checks=0,looks=0,first=0;
        for(;t<70000000;t++){
            need(!m.trap && !m.core_trap,"writer fault");
            pairs+=m.we;checks+=m.checking;looks+=m.watch;
            if(m.token_valid){
                seq.push_back(m.token_id);
                cout<<"piece "<<t<<" "<<m.step<<" "<<m.token_id<<" "<<+m.draft<<" "<<+m.draft_b_pin<<endl;
            }
            if(m.match_card){
                first++;
                cout<<"match "<<t<<" "<<+m.match_card<<" "<<+m.match_b<<" "<<+m.submit_cue<<" "<<+m.submit_b<<endl;
                need(m.submit_cue && !m.submit_b,"post condition");
            }
            if(m.phase==1){check_private(m);save(m,"offer");break;}
            advance(m);
        }
        need(seq==target && first==1 && pairs==32396 && checks==pairs && looks==59405756 && t<70000000,"stream");
        cout<<"review "<<t<<" "<<pairs<<" "<<checks<<" "<<looks<<endl;
        for(int which=0;which<3;which++){
            load(m,"offer");int starts=0,writes=0,votes=0;
            for(int k=0;k<12;k++){
                m.button=k==2 && which!=2;
                m.stop_late=which==1 && k==4;
                m.eval();
                cout<<"decision "<<which<<" "<<k<<" "<<+m.button<<" "<<+m.stop_late<<" "
                    <<+m.show<<" "<<+m.confirm<<" "<<+m.wr<<" "<<+m.effects<<" "<<m.journal<<" "
                    <<+m.shown_b<<" "<<+m.confirm_b<<" "<<+m.write_b<<" "<<+m.effect_b<<" "<<m.other_journal<<endl;
                votes+=m.confirm;starts+=m.effects;writes+=m.wr;
                advance(m);
            }
            need(votes==(which!=2) && votes==writes && starts==(which?0:2),"approval");
            need(m.journal==(writes?0x21402:0x1401) && m.other_journal==0x1401,"grant state");
            cout<<"result "<<which<<" "<<votes<<" "<<writes<<" "<<starts<<" "<<m.journal<<" "<<m.other_journal<<endl;
        }
        m.final();cout<<"PASS"<<endl;return 0;
    }catch(const std::exception& ex){std::cerr<<ex.what()<<endl;return 1;}
}
