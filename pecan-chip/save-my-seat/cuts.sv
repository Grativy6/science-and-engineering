module cuts_tb;
    reg clk=0,reset_n=1,paused=0,panel_ok=0,panel_lamp=0,mail_ok=0,requested_lamp=0,done=1;
    reg [2:0] panel_op=0;
    reg [1:0] panel_addr=1,install=1,destination=1;
    reg [12:0] verified_tag=0;
    reg [15:0] mem[0:3];
    wire [1:0] addr,start;
    wire [15:0] word_q=mem[addr];
    wire [15:0] wdata;
    wire idle,hold,pause_ack,wr;
    integer hits=0,phase,g,e,color,kind,n=0,stops=0;
    reg [15:0] initial_word,goal;
    seat_reader dut(.*);
    task tick;
        begin
            #1;if(wr&&done)mem[addr]<=wdata;
            clk=1;#1;
            if(start!==0)begin
                if(hits || !reset_n || paused || kind!=0 || start!=(1<<color) || mem[1]!=goal)
                    $fatal(1,"event without verified record");
                hits=hits+1;
            end
            clk=0;#1;
        end
    endtask
    task clear_inputs;
        begin panel_ok=0;mail_ok=0;done=1;end
    endtask
    task reboot;
        begin clear_inputs();reset_n=0;tick();reset_n=1;tick();end
    endtask
    task init;
        begin
            hits=0;paused=0;
            mem[0]=16'h1820;mem[2]=16'h1811;mem[3]=16'h1c00;mem[1]=initial_word;
            reboot();
        end
    endtask
    task launch;
        begin
            panel_ok=(kind!=0);mail_ok=1;panel_op=kind;panel_addr=1;
            destination=1;panel_lamp=color;requested_lamp=color;install=2;
            verified_tag={2'd1,2'd1,e[3:0],color[0],g[3:0]};
            tick();clear_inputs();
            if(!wr || wdata!==goal || addr!=1)$fatal(1,"target %h expected %h",wdata,goal);
        end
    endtask
    task trial;
        integer expected;
        begin
            init();launch();
            // Other inputs change while the memory adapter stalls.
            destination=0;panel_addr=3;verified_tag=0;panel_ok=1;mail_ok=1;done=0;
            repeat(2)tick();
            if(!wr || addr!=1 || wdata!==goal || hits)$fatal(1,"latched target");
            clear_inputs();
            // 0 old, 1 durable new cut inside programming, 2 after done,
            // 3 after readback, 4 after the possible start.
            if(phase==1)mem[1]=goal;
            if(phase>=2)repeat(phase-1)tick();
            reboot();expected=phase==0?initial_word:goal;
            if(mem[1]!=expected || hits!=(phase==4 && kind==0))$fatal(1,"cut");
            // Re-offer the exact OLD request. A lost panel command can
            // leave it live. A committed renewal or swap cannot.
            destination=1;requested_lamp=color;
            verified_tag={2'd1,2'd1,e[3:0],color[0],g[3:0]};
            if(phase==0 && kind!=0)paused=1; // hold the independent change interlock
            mail_ok=1;repeat(8)tick();clear_inputs();reboot();
            if(hits!=(kind==0 && (phase==0||phase==4)))$fatal(1,"replay");
            if(mem[0]!=16'h1820||mem[2]!=16'h1811||mem[3]!=16'h1c00)$fatal(1,"redirected");
            n=n+1;
        end
    endtask
    initial begin
        for(color=0;color<2;color=color+1)
        for(e=1;e<=15;e=e+1)
        for(g=1;g<=15;g=g+1)begin
            initial_word=(e<<12)+1024+(color?1:32)+((2*g-1)<<(color*5));
            for(kind=0;kind<5;kind=kind+1)begin
                case(kind)
                    0,2:goal=initial_word+(1<<(5*color));
                    1:goal=initial_word+((g==15?1:2)<<(5*color));
                    3:goal=e==15 ? 16'hf000 : ((e+1)<<12)+2048;
                    4:goal=e<<12;
                endcase
                for(phase=0;phase<5;phase=phase+1)trial();
                if(kind==0)begin
                    init();launch();tick();tick();paused=1;repeat(4)tick();
                    if(hits||!pause_ack||mem[1]!=goal)$fatal(1,"clamp");
                    stops=stops+1;
                end
            end
        end
        kind=0;initial_word=16'h1421;goal=16'h1422;e=1;g=1;color=0;
        init();launch();tick();mem[1]=16'hffff;tick();
        if(!hold || hits)$fatal(1,"false readback");
        if(n!=11250 || stops!=450)$fatal(1,"population");
        $display("PASS %0d cut schedules and %0d clamp trials, changed routes during stalls, readback mismatch",n,stops);
        $finish;
    end
endmodule
