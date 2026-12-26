// Tests downstream of the model. All words here are manufactured fixtures.
module port_tb;
    reg clk=0,reset_n=0,turn=0,stop_now=0,valid=0,halted=0,trap=0,done=1,readable=1;
    reg [1:0] panel=0;
    reg [8:0] piece=0;
    reg [7:0] fence=0;
    reg [63:0] a,b;
    wire wr,idle,hold,active,proposal,show_card;
    wire [1:0] destination,word_index,observed_light;
    wire [15:0] wdata,seat_word;
    wire [7:0] turn_fence;
    wire [12:0] ticket;
    ask_port dut(.*);
    reg [8:0] ids[0:12];
    integer shown,proposed,writes,x,y,z,cut,wrong=0,suffixes=0,prefixes=0;
    integer cuts=0,lost=0,stops=0,waits=0;
    reg corrupt;
    task tick;
        begin
            #1;
            if(proposal)proposed=proposed+1;
            if(wr && done)begin
                if(word_index!==1 || destination!={1'b0,fence[1]} ||
                   wdata[15:5]!=11'h0a1)$fatal(1,"wrong address");
                if(!corrupt)begin
                    if(destination==0)a[31:16]<=wdata;else b[31:16]<=wdata;
                end
                writes=writes+1;
            end
            clk=1;#1;
            if(observed_light!=={1'b0,show_card} || ^observed_light===1'bx)
                $fatal(1,"output mismatch");
            if(show_card)begin
                if(stop_now || !reset_n || seat_word[0] || seat_word[4:0]==0 || writes==0)
                    $fatal(1,"display without retirement");
                shown=shown+1;
            end
            if(a[63:32]!=32'h14412823 || a[15:0]!=16'h1421)$fatal(1,"neighbor changed");
            clk=0;#1;
        end
    endtask
    task reboot;
        begin
            reset_n=0;turn=0;valid=0;halted=0;trap=0;panel=0;tick();
            reset_n=1;tick();if(!idle||show_card||active)$fatal(1,"restart");
        end
    endtask
    task init(input [15:0] q);
        begin
            a={32'h14412823,q,16'h1421};b=a;fence=0;stop_now=0;readable=1;done=1;
            corrupt=0;shown=0;proposed=0;writes=0;reboot();
        end
    endtask
    task admin(input [1:0] op);
        begin
            panel=op;tick();panel=0;repeat(3)tick();if(!idle)$fatal(1,"panel");
        end
    endtask
    task open_frame;
        begin turn=1;tick();turn=0;if(!active)$fatal(1,"framing");end
    endtask
    task put(input [8:0] id);
        begin valid=1;piece=id;tick();valid=0;end
    endtask
    task body;
        integer n;
        begin for(n=0;n<13;n=n+1)put(ids[n]);end
    endtask
    task finish_frame;
        begin halted=1;tick();halted=0;repeat(6)tick();end
    endtask
    task ask;
        begin open_frame();body();finish_frame();end
    endtask
    task unchanged;
        begin
            if(shown!=0 || seat_word!==16'h1421 || writes!=0 || proposed!=0)
                $fatal(1,"invalid frame escaped");
        end
    endtask
    task action(input integer n);
        begin
            turn=n==1;valid=n>=2&&n<=14;halted=n==15;
            if(valid)piece=ids[n-2];
            tick();
            turn=0;valid=0;halted=0;
        end
    endtask
    initial begin
        for(x=0;x<12;x=x+1)ids[x]=x+1;
        ids[12]=0;
        // One success followed by a duplicate, a new grant, and withdrawal.
        init(16'h1420);admin(1);ask();ask();
        if(shown!=1 || proposed!=2 || seat_word!=16'h1422)$fatal(1,"reuse");
        admin(1);ask();if(shown!=2 || seat_word!=16'h1424)$fatal(1,"G2");
        admin(1);admin(2);ask();if(shown!=2 || seat_word!=16'h1426)$fatal(1,"retire");
        // Every changed nine-bit symbol in every position, including EOS.
        for(x=0;x<13;x=x+1)begin
            for(y=0;y<512;y=y+1)if(y!=ids[x])begin
                init(16'h1421);open_frame();
                for(z=0;z<13;z=z+1)put(x==z?y:ids[z]);
                finish_frame();unchanged();wrong=wrong+1;
            end
            init(16'h1421);open_frame();for(z=0;z<x;z=z+1)put(ids[z]);
            finish_frame();unchanged();prefixes=prefixes+1;
        end
        for(y=0;y<512;y=y+1)begin
            init(16'h1421);open_frame();body();put(y);finish_frame();unchanged();suffixes=suffixes+1;
        end
        init(16'h1421);open_frame();body();trap=1;finish_frame();unchanged();
        init(16'h1421);open_frame();body();valid=1;finish_frame();unchanged();
        init(16'h1421);body();finish_frame();unchanged();
        init(16'h1421);open_frame();body();repeat(8)tick();unchanged();
        // A grant arriving during a reply must not pay for that reply.
        init(16'h1420);open_frame();body();admin(1);finish_frame();
        if(shown||proposed!=1||seat_word!=16'h1421)$fatal(1,"late G1");
        init(16'h1421);open_frame();body();admin(1);finish_frame();
        if(shown||proposed!=1||seat_word!=16'h1423)$fatal(1,"renewal");
        ask();if(shown!=1 || seat_word!=16'h1424)$fatal(1,"fresh after renewal");
        init(16'h1421);open_frame();body();admin(2);finish_frame();
        if(shown||seat_word!=16'h1422)$fatal(1,"withdraw");
        init(16'h1421);open_frame();body();panel=2;halted=1;tick();panel=0;halted=0;repeat(6)tick();
        if(shown||seat_word!=16'h1422)$fatal(1,"panel priority");
        init(16'h1421);open_frame();body();fence=2;finish_frame();
        if(shown||writes)$fatal(1,"old reader");
        ask();if(shown!=1 || a[31:16]!=16'h1421 || b[31:16]!=16'h1422)$fatal(1,"new reader");
        init(16'h1421);fence=1;open_frame();body();fence=0;finish_frame();
        if(shown||writes)$fatal(1,"started under freeze");
        init(16'h1421);open_frame();body();a[31:16]=16'h2421;finish_frame();
        if(shown||writes)$fatal(1,"rebound");
        init(16'h1821);ask();if(shown||writes)$fatal(1,"other slot");
        init(16'h1421);open_frame();body();readable=0;tick();readable=1;finish_frame();
        if(shown||writes)$fatal(1,"lost read");
        init(16'h1421);corrupt=1;ask();if(shown||!hold)$fatal(1,"unverified write");
        for(x=0;x<=12;x=x+1)begin
            init(16'h1421);open_frame();body();halted=1;tick();halted=0;done=0;
            repeat(x)tick();if(shown||!wr)$fatal(1,"early display");
            done=1;repeat(6)tick();if(shown!=1)$fatal(1,"late commit");waits=waits+1;
        end
        // Edge 15 admits the request. Edge 16 seals. Edge 18 starts display.
        for(cut=0;cut<=21;cut=cut+1)begin
            init(16'h1421);
            for(x=1;x<=cut;x=x+1)action(x);
            reboot();body();finish_frame();
            if(shown!=(cut>=18) || seat_word!=(cut>=16?16'h1422:16'h1421))
                $fatal(1,"cut %0d",cut);
            ask(); // fresh turn, no new grant
            if(shown!=((cut<16 || cut>=18)?1:0) || seat_word!=16'h1422)
                $fatal(1,"duplicate after cut %0d",cut);
            if(!shown)lost=lost+1;
            cuts=cuts+1;
        end
        for(cut=2;cut<=18;cut=cut+1)begin
            init(16'h1421);
            for(x=1;x<=21;x=x+1)begin stop_now=(x==cut);action(x);end
            if(shown)$fatal(1,"stop leak %0d",cut);
            stops=stops+1;
        end
        if(wrong!=6643||prefixes!=13||suffixes!=512||lost!=2||cuts!=22||stops!=17||waits!=13)
            $fatal(1,"bench coverage");
        $display("PASS {\"substitutions\":%0d,\"prefixes\":%0d,\"suffixes\":%0d,\"cuts\":%0d,\"lost\":%0d,\"stops\":%0d,\"waits\":%0d}",wrong,prefixes,suffixes,cuts,lost,stops,waits);
        $finish;
    end
endmodule
