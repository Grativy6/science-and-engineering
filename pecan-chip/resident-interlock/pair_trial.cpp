// Appended to the existing launch, draft, power and review fixture.
// Faults are diagnostic changes to internal simulator arrays, never
// additional hardware inputs on the owner or helper side.
struct Scenario {
    string name;
    bool ask;
    uint32_t hidden,cell;
    int check;
    bool old;
    int expected; // -1 for stopped, 0 STOP alone, 1 exact question
};
static void exercise(J &m,Scenario test){
    load(m,"loaded");
    m.damage=0;m.protect=3;m.block_on_error=1;m.invitational=test.ask;
    const int address=test.old?0:2492;
    m.eval();
    cout<<"begin "<<test.name<<" "<<test.ask<<" "<<test.hidden<<" "<<test.cell<<" "<<test.check<<" "<<address<<endl;
    launch(m);
    int trip_count=0,read_count=0,cell_use=0,verify_count=0,inputs=0,proposals=0,cut=-1,first_use=-1;
    std::vector<int> generated;
    for(int t=0;t<71000000;t++){
        if(m.checking && !m.job && !m.step) {
            need(m.seen_h==m.calc_h && m.seen_c==m.calc_c,"broken initial pair");cut=t+1;
        }
        if(cut==t) {
            auto &h=m.rootp->MEM_HIDDEN[address];
            auto &c=m.rootp->MEM_CELLS[address];
            auto &p=m.rootp->MEM_MARKS[address];
            const auto h0=h,c0=c;const int p0=p;
            h^=test.hidden;c^=test.cell;p^=test.check;m.eval();
            cout<<"flip "<<test.name<<" "<<t<<" "<<h0<<" "<<c0<<" "<<p0<<" "<<h<<" "<<c<<" "<<+p<<endl;
        }
        if(m.watch){
            if(m.checking)verify_count++;
            else if(m.other_half)cell_use++;
            else read_count++;
            need(m.watch_addr<4984 && !m.we,"memory ports");
            if(!m.checking && first_use<0 && m.watch_addr==address && t>cut){
                first_use=t;
                cout<<"use "<<test.name<<" "<<t<<" "<<m.job<<" "<<m.step<<" "<<m.seen_h<<" "<<m.seen_c<<" "<<+m.monitor<<endl;
            }
        }
        need(!m.address_bad && !m.trip && !m.core_trap,"unexpected second fault");
        if(m.monitor) {
            need(m.trap && m.watch && m.watch_addr==address && !m.checking,"unexpected veto");trip_count++;
            cout<<"veto "<<test.name<<" "<<t<<" "<<m.watch_addr<<endl;
        }
        if(m.token_valid){
            cout<<"token "<<test.name<<" "<<t<<" "<<m.step<<" "<<m.token_id<<" "<<+m.draft<<endl;
            generated.push_back(m.token_id);
        }
        inputs+=m.we;proposals+=m.submit_cue;
        if(m.phase==1 || m.flow==7){
            int outcome=trip_count?-1:m.phase==1?1:0;
            cout<<"finish "<<test.name<<" "<<t<<" "<<read_count<<" "<<cell_use<<" "<<verify_count<<" "<<inputs
                <<" "<<trip_count<<" "<<proposals<<" "<<outcome<<" "<<m.journal<<endl;
            need(test.expected==outcome,"wrong decision");
            need(!m.writer_reset_n && m.journal==0x1401 && !m.effects,"old action");
            if(outcome<0){
                need(trip_count==1 && generated.empty() && !proposals && t==first_use+1,"missed interrupt");
                for(int i=0;i<16;i++){
                    m.button=i==2;tick(m);
                    need(!m.effects && !m.launch && !m.writer_reset_n && m.journal==0x1401,"unexpected restart");
                }
            }else{
                int n=outcome?13:1;
                need(generated==(outcome?target:std::vector<int>{0}),"incorrect pieces");
                need(read_count==1696032*n+3107920*(n-1) && cell_use==2492*(n-1) &&
                    inputs==verify_count && inputs==2492*n,"consumption counts");
                if(test.old)need(first_use==-1,"stale input used");
                if(outcome) {
                    save(m,"offered");
                    for(int k=0;k<3;k++)review(m,test.name,k);
                }
            }
            cout<<"done "<<test.name<<endl;return;
        }
        tick(m);
    }
    throw std::runtime_error("step budget");
}
int main(int argc,char** argv){
    try{
        VerilatedContext ctx;ctx.threads(1);ctx.commandArgs(argc,argv);
        auto model=std::make_unique<J>(&ctx,"desk");J& m=*model;
        m.block_on_error=1;prime(m);
        string group=argc>1?argv[1]:"early";
        constexpr uint32_t ONE=0x3f800000u, SIGN=0x80000000u;
        if(group=="early"){
            exercise(m,{"old",false,ONE,0,0,true,0});
            exercise(m,{"hidden",false,ONE,0,0,false,-1});
            exercise(m,{"single",false,SIGN,0,0,false,-1});
            exercise(m,{"companion",false,0,SIGN,0,false,-1});
            exercise(m,{"mark",false,0,0,1,false,-1});
            exercise(m,{"two",true,0x0c000000u,0,0,false,0});
            exercise(m,{"two_words",true,0x08000000u,SIGN,0,false,0});
        }else if(group=="split"){
            exercise(m,{"separate",true,0x08000000u,SIGN,0,false,-1});
            exercise(m,{"half_even",true,0x0c000000u,0,0,false,0});
            exercise(m,{"separate_old",false,ONE,SIGN,0,false,-1});
        }else if(group=="fresh")exercise(m,{group,true,0,0,0,false,1});
        else if(group=="even")exercise(m,{group,false,0x3f000000u,0,0,false,1});
        else if(group=="mixed")exercise(m,{group,false,ONE,SIGN,0,false,1});
        else if(group=="joint")exercise(m,{group,false,ONE,0,1,false,1});
        else throw std::runtime_error("trial");
        cout<<"PASS "<<group<<endl;model->final();return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<endl;return 1;}
}
