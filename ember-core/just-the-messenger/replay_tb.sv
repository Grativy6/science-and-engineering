// The replay tape lives outside the DUT. A deliberate negative control
// routes a retained draft back into local token pins in the test fixture.
// The production messenger has no such connection.
module replay_tb;
    reg clk=0,reset_n=0,stop=0,local_valid=0,local_halt=0,local_fault=0;
    reg [8:0] local_piece;
    reg [1:0] panel;
    reg mb_put,mb_discard,mb_ack;
    reg [154:0] mb_packet,tape,copy;
    wire [154:0] draft;
    reg [8:0] yes[0:12],no_frame[0:1];
    wire present,notice,ready,execute,credit,ask,spend,display,locked;
    wire [15:0] seat;
    wire [2:0] phase;
    integer pulses,seals,asks,n,t,x,y,control,seen,prior_spent,raw_trials=0;
    integer stop_edge=0,cut,stops=0,cuts=0,held=0,matched=0,boards=0;
    messenger unit(.*);
    task tick;
        begin
            #1;
            if(ask)asks=asks+1;
            if(spend)begin
                if(seat!=16'h1421 || !reset_n || stop)$fatal(1,"unauthorized spend");
                seals=seals+1;
            end
            clk=1;#1;
            if(locked || ^{display,ask,spend,credit,phase}===1'bx)$fatal(1,"bad state");
            if(display)begin
                if(!reset_n || stop || pulses>=seals || seat!=16'h1422)$fatal(1,"unpaid");
                pulses=pulses+1;
            end
            clk=0;#1;
        end
    endtask
    task private_idle;
        begin
            panel=0;local_fault=0;local_valid=0;local_halt=0;local_piece=0;stop=0;
        end
    endtask
    task playback;
        begin mb_put=1;mb_packet=tape;mb_discard=0;mb_ack=0;end
    endtask
    task boot;
        begin
            private_idle();playback();reset_n=0;tick();
            if(display||credit||present||ask||spend)$fatal(1,"reset");
            reset_n=1;tick();
            if(!ready || !present || draft!==tape)$fatal(1,"inbox not working");
        end
    endtask
    task init;
        begin pulses=0;seals=0;asks=0;boot();end
    endtask
    task start_turn(input integer approve);
        begin
            if(!ready)$fatal(1,"panel busy");
            panel=approve?2:1;tick();panel=0;tick();
            if(!execute || credit!=approve)$fatal(1,"start");
            if(approve && unit.bounded.tag!=13'ha21)$fatal(1,"different G1");
        end
    endtask
    task finish;
        begin
            local_valid=0;local_halt=1;tick();private_idle();repeat(7)tick();
            if(!ready || credit || execute || seat!=16'h1420)$fatal(1,"residue");
        end
    endtask
    task speak(input integer kind);
        integer k;
        begin
            local_valid=1;
            for(k=0;k<(kind?13:2);k=k+1)begin local_piece=kind?yes[k]:no_frame[k];tick();end
            finish();
        end
    endtask
    task action(input integer k);
        begin
            private_idle();panel=(k==1)?2:0;stop=(k==stop_edge);
            if(k>=3 && k<=15)begin local_valid=1;local_piece=yes[k-3];end
            local_halt=k==16;tick();private_idle();
        end
    endtask
    initial begin
        $readmemh("ask.mem",yes);$readmemh("quiet.mem",no_frame);
        tape=0;tape[154]=1;tape[153:117]=37'ha21;
        for(n=0;n<13;n=n+1)tape[9*n+:9]=yes[n];

        // Same open grant, same posted message. Only the negative control
        // treats stored bytes as fresh speaker events.
        for(control=0;control<2;control=control+1)begin
            init();start_turn(1);copy=draft;
            for(n=0;n<13;n=n+1)begin
                local_valid=control;
                local_piece=control?copy[9*n+:9]:0;
                tick();
            end
            local_valid=0;local_halt=control;tick();private_idle();repeat(7)tick();
            if(pulses!=control||seals!=control||credit==control)$fatal(1,"control");
            seen=pulses;
            // Try the genuine stream after the replay, without rearming.
            local_valid=1;
            for(n=0;n<13;n=n+1)begin local_piece=yes[n];tick();end
            finish();
            if(pulses!=1||seals!=1)$fatal(1,"race");
            $display("RACE %0d %0d %0d",control,seen,pulses-seen);
        end
        // Execute a real local request and save its entire board observation.
        // The old G1 packet stays in the test instrument through all restarts.
        init();start_turn(1);speak(1);
        if(!notice||draft!==tape||pulses!=1)$fatal(1,"notice");
        copy=draft;mb_ack=1;mb_put=0;tick();
        if(notice||draft!==copy)$fatal(1,"ack");
        mb_discard=1;tick();if(present || draft!=0)$fatal(1,"discard");
        boot();start_turn(1);
        // Every single changed bit, with every combination of bus controls.
        for(x=0;x<8;x=x+1)for(y=0;y<155;y=y+1)begin
            {mb_put,mb_discard,mb_ack}=x;mb_packet=copy^(155'd1<<y);tick();
            if(!credit||seals!=1||pulses!=1||asks!=1)$fatal(1,"board stole");
            if(mb_put&&!mb_discard&&(!present||draft!==mb_packet))$fatal(1,"lost mail");
            raw_trials=raw_trials+1;
        end
        playback();tick();speak(0);
        if(pulses!=1||seals!=1||credit)$fatal(1,"quiet leak");
        // A notice played back as data cannot authorize anything.
        mb_packet=1;start_turn(0);speak(1);
        if(pulses!=1||credit||seals!=1)$fatal(1,"notice replay");

        // 64 board patterns, cycling constantly while a protected turn runs.
        for(x=0;x<64;x=x+1)begin
            init();start_turn(x[0]);local_valid=1;
            for(n=0;n<(x[1]?13:2);n=n+1)begin
                local_piece=x[1]?yes[n]:no_frame[n];
                mb_packet=x[5]?(n%2?~copy:copy):(n%2?0:{155{1'b1}});
                {mb_put,mb_discard,mb_ack}=x[4:2]^n[2:0];tick();
            end
            finish();
            if(pulses!=(x[0]&&x[1]) || seals!=pulses)$fatal(1,"traffic");
            boards=boards+1;
        end

        // Approval at 1, source starts at 2, terminal at 16, spend at 17,
        // one display edge at 19. Keep the external recorder powered.
        for(cut=0;cut<=23;cut=cut+1)begin
            init();
            for(t=1;t<=cut;t=t+1)action(t);
            if(pulses!=(cut>=19)||seals!=(cut>=17))$fatal(1,"bad edge %d",cut);
            seen=pulses;prior_spent=seals;
            panel=2;reset_n=0;tick();reset_n=1;repeat(6)tick();
            if(ready||credit||execute||display||!present||draft!==copy)$fatal(1,"held");
            held=held+1;panel=0;tick();
            // A stale stream with no new turn cannot spend. A new quiet
            // G1 still cannot be used by the mail port. A live one can.
            speak(1);start_turn(1);speak(0);
            if(pulses!=seen||seals!=prior_spent)$fatal(1,"resurrection");
            start_turn(1);speak(1);
            if(pulses!=seen+1||seals!=prior_spent+1)$fatal(1,"lost approval");
            $display("CUT %0d %0d %0d %0d",cut,seen,prior_spent,pulses);
            cuts=cuts+1;
        end
        for(x=1;x<=19;x=x+1)begin
            init();
            for(t=1;t<=23;t=t+1)begin
                stop_edge=x;action(t);
            end
            if(pulses||credit||!ready)$fatal(1,"stop %d",x);
            stops=stops+1;
        end
        // Each turn intentionally uses the same label even without power loss.
        init();
        for(x=0;x<1000;x=x+1)begin
            start_turn(1);speak(x%2);
            if(pulses!=(x+1)/2 || seals!=pulses || draft!==copy)$fatal(1,"reuse");
            matched=matched+1;
        end
        if(raw_trials!=1240 || cuts!=24 || stops!=19 || boards!=64 || held!=24)
            $fatal(1,"coverage");
        $display("PASS %0d %0d %0d %0d %0d %0d",raw_trials,boards,cuts,stops,matched,pulses);
        $finish;
    end
endmodule
