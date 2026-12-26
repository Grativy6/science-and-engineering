module tests;
    reg clk=0,rst=0,present=1,rail=1,done=1;
    reg [4:0] ok=31;
    reg [7:0] journal,seal;
    wire write_j,write_s,effect;
    wire [1:0] state;
    integer starts,old,flags,ix,raw,scenarios;
    ticket_bridge dut(clk,rst,present,ok[0],ok[1],ok[2],ok[3],ok[4],rail,
                      journal,seal,done,write_j,write_s,effect,state);
    task tick;
        begin
            #1;
            if(effect) begin
                if(journal!=0 || seal!=0 || ok!=31 || !rst || !rail || starts!=0)
                    $fatal(1,"start without all conditions");
                starts=starts+1;
            end
            clk=1;
            if(write_j && done) journal<=0;
            if(write_s) seal<=0;
            #1;clk=0;#1;
        end
    endtask
    task fresh;
        begin
            rst=0;rail=1;present=1;ok=31;done=1;starts=0;journal=255;seal=255;
            tick();rst=1;
        end
    endtask
    task recover;
        begin
            rst=0;rail=0;tick();
            if(effect||write_j||write_s)$fatal(1,"unpowered output");
            rst=1;rail=1;repeat(12)tick();
        end
    endtask
    initial begin
        scenarios=0;
        for(flags=0;flags<32;flags=flags+1)begin
            fresh();ok=flags;repeat(8)tick();recover();
            if(starts!=(flags==31))$fatal(1,"qualifier mismatch");
            scenarios=scenarios+1;
        end
        // 0 before, 1 journal writing, 2 dispatch, 3 seal writing,
        // 4 live permit, 5 already started. Only interrupted bytes change.
        for(ix=0;ix<=5;ix=ix+1)begin
            for(raw=0;raw<((ix==1||ix==3)?256:1);raw=raw+1)begin
                fresh();repeat(ix)tick();#1;
                if(ix==1)begin
                    if(!write_j || write_s)$fatal(1,"journal boundary");journal=raw;
                end
                if(ix==3)begin
                    if(!write_s || write_j)$fatal(1,"seal boundary");seal=raw;
                end
                old=starts;
                recover();
                if(old!=(ix==5) || starts!=(ix==0 || (ix==1 && raw==255) || ix==5))
                    $fatal(1,"unexpected restart");
                scenarios=scenarios+1;
            end
        end
        for(flags=0;flags<5;flags=flags+1)begin
            fresh();tick();done=0;
            ok[flags]=0;tick();ok=31;tick();done=1;repeat(8)tick();recover();
            if(starts!=0)$fatal(1,"qualification loss while stalled");
            scenarios=scenarios+1;
            for(ix=2;ix<=4;ix=ix+1)begin
                fresh();repeat(ix)tick();
                ok[flags]=0;tick();ok=31;repeat(8)tick();recover();
                if(starts!=0)$fatal(1,"revival");
                scenarios=scenarios+1;
            end
        end
        fresh();present=0;repeat(10)tick();
        if(starts||journal!=255||seal!=255)$fatal(1,"spontaneous use");
        present=1;tick();done=0;repeat(7)tick();done=1;repeat(10)tick();recover();
        if(starts!=1)$fatal(1,"honest stalled request");
        scenarios=scenarios+1;
        $display("PASS %0d controller scenarios: 32 qualifier patterns, 516 power cuts, 20 withdrawals of qualification, 1 idle/stall/success.",scenarios);
        $finish;
    end
endmodule
