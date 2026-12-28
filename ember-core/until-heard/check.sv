// One-step characterization plus a sequential cold restart from every byte pair.
module test;
    reg clk, sender_up, pecan_up, grant, withdraw, quiet, finished;
    reg [7:0] w,a;
    wire ready,reader_reset_n,issue,veto,pending,acknowledged;
    wire [2:0] command;
    pecan_mailbox dut(.*);
    wire [8:0] outs={ready,reader_reset_n,issue,veto,pending,acknowledged,command};
    wire [4:0] now={dut.state,dut.ticket,dut.sealed};
    integer f,n,i,j,k,cycles,total;
    reg [4:0] regs,next;
    reg [6:0] drives;
    reg [8:0] expected;
    reg [2:0] op;
    reg expected_stop,seen;
    initial begin
        clk=0;total=0;
        f=$fopen("vectors.txt","r");
        if (!f) $fatal(1,"vectors missing");
        while (!$feof(f)) begin
            n=$fscanf(f,"%h %h %h %h %h %h\n",regs,w,a,drives,expected,next);
            if(n!=6) $fatal(1,"bad vector %0d",total);
            sender_up=1;pecan_up=1;withdraw=0;clk=0;#1;
            {dut.state,dut.ticket,dut.sealed}=regs;#1;
            if(drives[0]) begin withdraw=1;#1;withdraw=0;#1;end
            {sender_up,pecan_up,grant,withdraw,quiet,finished}=drives[6:1];#1;
            if(outs!==expected)$fatal(1,"outputs row %0d got %b want %b",total,outs,expected);
            clk=1;#1;
            if(now!==next)$fatal(1,"state row %0d got %b want %b",total,now,next);
            total=total+1;
        end
        $fclose(f);
        $display("one_step %0d",total);
        // No state injection below. Force a power loss and hold the old grant high.
        quiet=1;withdraw=0;finished=0;grant=1;cycles=0;
        for (i=0;i<256;i=i+1) for(j=0;j<256;j=j+1) begin
            clk=0;sender_up=0;pecan_up=0;w=i[7:0];a=j[7:0];#1;
            if (outs!==9'b000100000 || now!==0)$fatal(1,"reset");
            sender_up=1;pecan_up=1;#1;
            expected_stop=(w!=0);seen=0;
            for(k=0;k<6;k=k+1)begin
                if(issue||ready||reader_reset_n||!veto)$fatal(1,"stale grant");
                if(acknowledged)begin
                    if(w==0 || a!=255)$fatal(1,"unearned ack");
                    seen=1;
                end
                if(expected_stop&&!seen&&!pending)$fatal(1,"missing stop");
                op=command;
                if(op==3&&!seen)$fatal(1,"early cleanup");
                if(op==2 && (k==0 || w==0))$fatal(1,"premature ack");
                if(op==4&&w!=0)$fatal(1,"return too soon");
                clk=1;#1;
                case(op)
                 0:;
                 2:a=255;
                 3:w=0;
                 4:a=0;
                 default:$fatal(1,"spontaneous command");
                endcase
                #1;clk=0;#1;
            end
            if(w!=0||a!=0||seen!=expected_stop||ready)$fatal(1,"stuck");
            grant=0;#1;clk=1;#1;clk=0;#1;
            if(!ready||issue||!veto)$fatal(1,"did not rearm");
            grant=1;cycles=cycles+1;
        end
        $display("cold_pairs %0d",cycles);
        $finish;
    end
endmodule
