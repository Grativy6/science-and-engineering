// Full-width boundary fixture. Hierarchical deposits below are test-only
// starting images and fault injections. They are absent from last_copy.
module fault_tb;
    reg clk=0,reset_n=0,recycle=0,readable=1,erase_done=1,word_done=1;
    reg [5:0] online=63;
    reg [1:0] command=0;
    reg end_now=0,send_new=0,copy_saved=0,deliver=0;
    reg [116:0] symbols;
    reg [5:0] destinations=0;
    reg [2:0] selected=0;
    wire [5:0] dirty,checked,erase;
    wire [2:0] state;
    wire [36:0] source_label;
    wire ready,live,credit,ask,show_card,locked,in_flight;
    wire traffic,wrap_commit,zero_gen,advance,seal;
    wire [15:0] gen_nv,seat_nv;
    last_copy #(.INITIAL_GEN(16'hffff),.INITIAL_SEAT(16'h1420)) d(.*);
    reg [8:0] ids[0:12];
    reg [154:0] old,hidden;
    reg [63:0] evidence[0:20];
    wire [63:0] view={gen_nv,seat_nv,dirty,checked,erase,state,ready,live,credit,
                      ask,show_card,locked,in_flight,traffic,wrap_commit,zero_gen,advance};
    integer hits,wraps,early,writes,erased,wait_e,wait_w;
    integer i,j,k,x,t,cut,mask,ports,mode,probe,count=0,matrix=0,late=0,drops=0;
    integer missing=0,after=0,pre=0,visible=0;
    task neutral;
        begin recycle=0;command=0;end_now=0;send_new=0;copy_saved=0;
              deliver=0;selected=0;destinations=0;end
    endtask
    task edge_once;
        begin
            #1;
            if(wrap_commit)begin
                if(online!=63 || !readable || checked!=63 || dirty!=0 || traffic ||
                   in_flight || live || ready || seal || advance || gen_nv!=65535 ||
                   seat_nv!=16'h1420 || !word_done || !reset_n)$fatal(1,"bad recycle");
                wraps=wraps+1;
            end
            if(erase && erase_done)erased=erased+1;
            if(seal&&word_done&&traffic)writes=writes+1;
            clk=1;#1;
            if(^{show_card,dirty,gen_nv,locked}===1'bx)$fatal(1,"unknown");
            if(show_card)hits=hits+1;
            if(wraps>1 || (!traffic && (live || credit || show_card)))$fatal(1,"unfenced");
            clk=0;#1;
        end
    endtask
    task init(input integer contents);
        integer n;
        begin
            hits=0;wraps=0;writes=0;erased=0;
            neutral();online=63;readable=1;word_done=1;erase_done=1;reset_n=0;
            d.gen_nv=16'hffff;d.seat_nv=16'h1420;
            for(n=0;n<6;n=n+1)d.memory.cells[n]=(contents>>n)&1?old:0;
            edge_once();reset_n=1;repeat(6)edge_once();
            if(!ready||dirty!=contents||locked||gen_nv!=65535)$fatal(1,"initial");
        end
    endtask
    task arm;
        begin
            if(!ready||gen_nv!=0||dirty||credit)$fatal(1,"unsafe arming point");
            command=2;edge_once();command=0;repeat(7)edge_once();
            if(!credit||source_label!=37'ha21||writes!=1)$fatal(1,"no fresh grant");
        end
    endtask
    task deliver_from(input integer slot);
        begin
            selected=slot;deliver=1;edge_once();deliver=0;repeat(23)edge_once();
        end
    endtask
    task fresh;
        begin
            destinations=1;send_new=1;edge_once();send_new=0;
            if(d.memory.cells[0]!==old)$fatal(1,"unequal fresh message");
            deliver_from(0);deliver_from(0);
        end
    endtask
    task row(input integer reason,input integer n);
        begin
            $display("ROW %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",reason,n,state,dirty,
                     checked,erase,gen_nv,traffic,ready,locked);
        end
    endtask
    // The same controller-visible history is used for a controlled mailbox
    // and for a mailbox with an unobserved, independently restorable copy.
    task twin(input integer outside);
        integer n;
        begin
            init(63);hidden=outside?old:0;
            for(n=0;n<=20;n=n+1)begin
                if(!outside)begin evidence[n]=view;row(0,n);end
                else if(evidence[n]!==view)$fatal(1,"observable histories differ");
                if(n<20)begin recycle=n==0;edge_once();end
            end
            if(wraps!=1 || dirty || erased!=6 || !ready)$fatal(1,"wrap failed");
            arm();
            // Fault model only. A backup outside the inventory restores
            // an exact authenticated frame to an otherwise unused slot.
            if(outside)d.memory.cells[5]=hidden;
            deliver_from(5);early=hits;
            if(!outside)fresh();
            else begin
                if(!ready || credit)$fatal(1,"wrong user of G1");
                // A new request is attempted too. No credit remains.
                destinations=1;send_new=1;edge_once();send_new=0;deliver_from(0);
            end
            if(early!=outside || hits!=1)$fatal(1,"counterexample");
            $display("TWIN %0d %0d %0d %0d",outside,early,hits-early,wraps);
        end
    endtask

    initial begin
        $readmemh("frame.mem",ids);
        for(i=0;i<13;i=i+1)symbols[i*9+:9]=ids[i];
        old={1'b1,37'ha21,symbols};
        twin(0);twin(1);

        // Every initial subset crossed with every online subset. A witness
        // is required even for an absent store the bench knows to be empty.
        for(mask=0;mask<64;mask=mask+1)for(ports=0;ports<64;ports=ports+1)begin
            init(mask);online=ports;recycle=1;edge_once();recycle=0;repeat(20)edge_once();
            if(ports==63)begin
                if(!ready||dirty||!wraps||locked||gen_nv!=0)$fatal(1,"available");
            end else begin
                if(!locked||ready||wraps||credit||gen_nv!=65535)$fatal(1,"offline");
                missing=missing+1;
            end
            matrix=matrix+1;
        end

        // Immediate, delayed erasure and delayed generation commits.
        // Drive traffic, approvals and duplicate requests against the fence.
        for(mask=0;mask<64;mask=mask+1)
        for(wait_e=0;wait_e<=2;wait_e=wait_e+2)
        for(wait_w=0;wait_w<=3;wait_w=wait_w+3)
        for(cut=0;cut<=20+wait_e+wait_w;cut=cut+1)begin
            init(mask);
            for(t=1;t<=cut;t=t+1)begin
                if(t<=14+wait_e+wait_w)begin
                    recycle=t==1;copy_saved=1;send_new=0;destinations=63;selected=5;
                    command=2'b10;
                    if(t%3==0)begin deliver=1;copy_saved=0;end
                    else if(t%3==1 && t>1)begin send_new=1;copy_saved=0;end
                    else deliver=0;
                end else neutral();
                erase_done=!(t>=2 && t<2+wait_e);
                word_done=!(t>=14+wait_e && t<14+wait_e+wait_w);
                edge_once();neutral();
                if(credit||writes||live||hits)$fatal(1,"busy input escaped");
            end
            if(wraps!=(cut>=14+wait_e+wait_w))$fatal(1,"wrong cut edge %d",cut);
            if(!wraps)pre=pre+1;else after=after+1;
            // The held controls at boot cannot authorize a wrap or a turn.
            reset_n=0;recycle=1;command=2;word_done=1;erase_done=1;
            edge_once();reset_n=1;repeat(4)edge_once();
            if(traffic||credit||ready||hits)$fatal(1,"held controls");
            neutral();repeat(6)edge_once();
            if(gen_nv==16'hffff)begin
                // The old seal must remain blocked before a fresh sweep.
                command=2;edge_once();command=0;repeat(6)edge_once();
                if(credit||live||writes||wraps||!ready)$fatal(1,"old resumed");
                recycle=1;edge_once();recycle=0;repeat(20)edge_once();
            end
            if(gen_nv!=0||wraps!=1||dirty||!ready||credit||hits)$fatal(1,"recovery");
            arm();
            for(x=0;x<6;x=x+1)begin
                selected=x;deliver=1;edge_once();deliver=0;
                if(in_flight||!credit||hits)$fatal(1,"survival");
            end
            fresh();
            if(hits!=1||credit||!ready||writes!=1)$fatal(1,"new request");
            count=count+1;
        end
        // An offline store at any sample through the commit dominates.
        for(x=0;x<6;x=x+1)for(k=1;k<=14;k=k+1)begin
            init(63);
            for(t=1;t<=20;t=t+1)begin
                recycle=t==1;online=(t==k)?(63^(1<<x)):63;edge_once();
            end
            if(wraps||!locked||ready)$fatal(1,"missing endpoint");
            drops=drops+1;
        end
        // Reinsert one nonzero physical bit after all six readbacks,
        // including valid=0 remnants and all payload/label positions.
        for(x=0;x<6;x=x+1)for(i=0;i<155;i=i+1)begin
            init(63);recycle=1;edge_once();recycle=0;repeat(12)edge_once();
            if(state!=4||dirty||checked!=63)$fatal(1,"precondition");
            d.memory.cells[x]=155'b1<<i;edge_once();
            if(wraps||!locked||gen_nv!=65535)$fatal(1,"late residue");
            late=late+1;
        end
        // Reader snapshots used in the replay. Offline, stuck bit and
        // last-instant residue all stay closed until a fresh recovery.
        for(mode=1;mode<=3;mode=mode+1)begin
            init(63);row(mode,0);
            for(t=1;t<=20;t=t+1)begin
                recycle=t==1;
                if(mode==1 && t==8)online=31;
                if(mode==2 && t==7)d.memory.cells[2]=1;
                if(mode==3 && t==14)d.memory.cells[0]=1;
                edge_once();row(mode,t);
            end
            if(!locked || wraps || ready || credit)$fatal(1,"bad control");
        end
        if(matrix!=4096||missing!=4032||count!=6016||late!=930||drops!=84)
            $fatal(1,"coverage %d %d",matrix,count);
        $display("TOTAL %0d %0d %0d %0d %0d %0d %0d",matrix,missing,count,pre,after,late,drops);
        $finish;
    end
endmodule
