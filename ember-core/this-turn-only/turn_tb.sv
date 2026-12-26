// Direct tests at the boundary. A test may set the retained word only
// when creating an independent fixture, never during an ordinary reboot.
module turn_tb;
    reg clk=0,reset_n=0,end_now=0,readable=1,done=1,valid=0,halted=0,trap=0;
    reg [1:0] command=0;
    reg [7:0] fence=0;
    reg [15:0] journal;
    reg [20:0] rx_label,old,fresh;
    reg [8:0] piece;
    wire write_nv,ready,live,credit,locked,ask,show_card;
    wire [15:0] write_data;
    wire [20:0] source_label;
    wire [3:0] phase;
    turn_guard dut(.*);
    reg [8:0] question[0:12],silence[0:1];
    integer hits,writes,asks,step,gen,who,mode,cut,loops=0,late=0,retry=0;
    integer seen,after_gap,retained,stops=0,waits=0,interleaves=0,x,y;
    reg drop;
    task tick;
        begin
            #1;
            if(ask)asks=asks+1;
            if(write_nv && done)begin
                if(journal[0]||write_data!=journal+2||write_data[15:5]!=journal[15:5])
                    $fatal(1,"unclosed or wrong write");
                writes=writes+1;
                if(!drop)journal<=write_data;
            end
            clk=1;#1;
            if(show_card===1'bx || credit===1'bx)$fatal(1,"unknown signal");
            if(show_card)begin
                if(!reset_n||end_now||!readable||journal[0]||!asks||!writes)
                    $fatal(1,"display outside contract");
                hits=hits+1;
            end
            if(credit && (!live || journal[0] || journal[4:0]==0 ||
                           source_label[3:0]!=journal[4:1]))$fatal(1,"unbacked credit");
            clk=0;#1;
        end
    endtask
    task neutral;
        begin command=0;valid=0;halted=0;trap=0;end_now=0;rx_label=0;piece=0;end
    endtask
    task boot;
        begin
            neutral();reset_n=0;tick();
            if(write_nv||show_card||live||credit||source_label)$fatal(1,"reset");
            reset_n=1;tick();
        end
    endtask
    task init(input [15:0] q,input [7:0] owner);
        begin
            hits=0;writes=0;asks=0;fence=owner;journal=q;
            drop=0;done=1;readable=1;old=0;boot();
        end
    endtask
    task start_turn(input integer funding);
        begin
            if(!ready)$fatal(1,"not ready");
            command=funding?2:1;tick();command=0;repeat(4)tick();
            if(!live||credit!=funding)$fatal(1,"unable to start");
            fresh=source_label;
        end
    endtask
    task deliver(input [20:0] label_in,input integer kind);
        integer n;
        begin
            rx_label=label_in;valid=1;
            for(n=0;n<(kind?13:2);n=n+1)begin
                piece=kind?question[n]:silence[n];tick();
            end
            valid=0;halted=1;tick();neutral();repeat(7)tick();
        end
    endtask
    // Action 1 takes an independent approval. Write on 2, check on 3,
    // capture on 4, pieces on 5..17, terminal event 18, display on 21.
    task advance(input integer n,input integer kind);
        begin
            command=(n==1)?2:0;
            valid=n>=5 && n<=(kind?17:6);
            if(valid)piece=kind?question[n-5]:silence[n-5];
            halted=n==18;rx_label=old;
            tick();
            if(n==4)old=source_label;
            command=0;valid=0;halted=0;
        end
    endtask
    task sample(input integer kind,input integer n);
        begin
            $display("STEP %0d %0d %0d %0d %0d %0d %0d %0d %0d",kind,n,phase,journal,
                     credit,live,asks,hits,writes);
        end
    endtask
    initial begin
        for(x=0;x<12;x=x+1)question[x]=x+1;
        question[12]=0;silence[0]=13;silence[1]=0;
        for(mode=0;mode<2;mode=mode+1)begin
            init(16'h1420,0);sample(mode,0);
            for(step=1;step<=24;step=step+1)begin advance(step,mode);sample(mode,step);end
            if(!ready || credit || writes!=1 || hits!=mode || journal!=16'h1422)$fatal(1,"baseline");
            start_turn(0);deliver(fresh,1);
            if(hits!=mode||writes!=1||journal!=16'h1422)$fatal(1,"carried over");
        end
        // Every grant number and both reader ports. Cut at every boundary.
        for(who=0;who<2;who=who+1)for(gen=0;gen<15;gen=gen+1)
        for(mode=0;mode<2;mode=mode+1)for(cut=0;cut<=24;cut=cut+1)begin
            init(16'h1420+2*gen,2*who);
            for(step=1;step<=cut;step=step+1)advance(step,mode);
            retained=16'h1420+2*gen+2*(cut>=2);
            if(journal!=retained||hits!=(mode && cut>=21))$fatal(1,"cut %0d",cut);
            seen=hits;
            // Power returns with the grant input held. It must come low.
            neutral();command=2;reset_n=0;tick();reset_n=1;repeat(5)tick();
            if(credit||ready||live||journal!=retained||write_nv||hits!=seen)$fatal(1,"held panel");
            command=0;tick();deliver(old,1);
            if(!ready||credit||hits!=seen||journal!=retained)$fatal(1,"late after boot");
            start_turn(0);deliver(fresh,1);
            if(hits!=seen||journal!=retained||!ready)$fatal(1,"free restart");
            after_gap=hits;
            if(journal[4:0]<30)begin
                start_turn(1);
                if(fresh==old)$fatal(1,"reused published label");
                deliver(old,1);
                if(!credit||hits!=seen||!live)$fatal(1,"stale reached new turn");
                if(cut>=4)late=late+1;
                deliver(fresh,1);
                if(hits!=seen+1||journal!=retained+2||!ready)$fatal(1,"fresh G failed");
                deliver(fresh,1);
                if(hits!=seen+1)$fatal(1,"duplicate");
                retry=retry+1;
            end else begin
                command=2;tick();command=0;repeat(5)tick();
                if(!ready||credit||live||journal!=retained||hits!=seen)$fatal(1,"wrap");
            end
            if(gen==0 && who==0)
                $display("CUT %0d %0d %0d %0d %0d %0d",mode,cut,retained,seen,after_gap,hits);
            loops=loops+1;
        end
        // A stop takes priority up to and including the actual display edge.
        for(x=1;x<=21;x=x+1)begin
            init(16'h1420,0);
            for(step=1;step<=24;step=step+1)begin end_now=step==x;advance(step,1);end
            if(hits||credit||!ready)$fatal(1,"stop on edge %0d",x);
            stops=stops+1;
        end
        for(x=0;x<=16;x=x+1)begin
            init(16'h1420,0);done=0;advance(1,1);repeat(x)tick();
            if(live||credit||journal!=16'h1420||!write_nv)$fatal(1,"early");
            done=1;repeat(3)tick();if(!credit||writes!=1)$fatal(1,"late");
            end_now=1;tick();neutral();tick();if(!ready||credit)$fatal(1,"mute without halt");
            waits=waits+1;
        end
        // Every one-bit label change at every piece position and at HALT.
        for(x=0;x<21;x=x+1)for(y=0;y<14;y=y+1)begin
            init(16'h1420,0);start_turn(1);
            for(step=0;step<14;step=step+1)begin
                rx_label=fresh^((step==y)?(21'd1<<x):0);
                valid=step<13;halted=step==13;
                if(valid)piece=question[step];tick();
            end
            neutral();repeat(7)tick();
            if(hits || asks)$fatal(1,"misbound event");
            end_now=1;tick();interleaves=interleaves+1;
        end
        init(16'h1420,0);drop=1;advance(1,1);repeat(4)tick();
        if(!locked||credit||live)$fatal(1,"missing readback");
        init(16'h1420,0);start_turn(1);fence=2;tick();if(!locked||credit)$fatal(1,"replaced reader");
        init(16'h1420,0);start_turn(1);readable=0;tick();if(!locked||credit)$fatal(1,"lost storage");
        init(16'h1420,0);start_turn(1);trap=1;tick();if(credit||live)$fatal(1,"fault");
        init(16'h1420,0);start_turn(1);command=2;repeat(3)tick();command=0;deliver(fresh,0);
        if(writes!=1||hits||credit||!ready)$fatal(1,"queued approval");
        init(16'h1420,0);start_turn(1);end_now=1;tick();neutral();tick();deliver(fresh,1);
        if(hits||!ready||credit)$fatal(1,"late after cancel");
        for(x=0;x<16;x=x+1)begin
            init(16'h1421+2*x,0);command=2;repeat(5)tick();
            if(live||writes||credit)$fatal(1,"legacy open grant imported");
        end
        if(loops!=1500||retry!=1408||late!=1176||interleaves!=294||stops!=21||waits!=17)
            $fatal(1,"coverage %0d %0d %0d",loops,retry,late);
        $display("PASS %0d %0d %0d %0d %0d %0d",loops,retry,late,interleaves,stops,waits);
        $finish;
    end
endmodule
