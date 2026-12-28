// Isolated cell fixture. The two retained bytes sit outside the reset domain.
module test;
    reg clk, sender_up,pecan_up,grant,withdraw,quiet,finished,launched,take;
    reg [7:0] w,a;
    wire ready,reader_reset_n,issue,veto,pending,acknowledged,present,malformed;
    wire [3:0] reason;
    wire [2:0] command;
    wire [7:0] target;
    reason_slot dut(.*);
    integer i,j,k,m,q,good,bad,drop,none,acksteps,cuts;
    reg [3:0] tag;
    reg [2:0] c;
    reg [7:0] t;
    function automatic [3:0] known(input [7:0] v);
        case(v)
          8'h01,8'h10,8'h11: known=1;
          8'h02,8'h20,8'h22: known=2;
          8'h04,8'h40,8'h44: known=4;
          8'h08,8'h80,8'h88: known=8;
          default: known=0;
        endcase
    endfunction
    task automatic boot;
        begin
            clk=0;sender_up=0;pecan_up=0;take=1;grant=1;quiet=1;#1;
            if(issue||!veto||ready||command||present||reason)$fatal(1,"off");
            sender_up=1;pecan_up=1;#1;
        end
    endtask
    task automatic tick;
        begin
            c=command;t=target;
            if(c==1||issue||reader_reset_n||ready||!veto)$fatal(1,"stale grant");
            if(c==2 && (t!={tag,tag} || !quiet))$fatal(1,"bad repair");
            if(c==3 && (a!={tag,tag}||!acknowledged))$fatal(1,"early erase");
            if(c==4 && (w!=0||take==0))$fatal(1,"pickup");
            clk=1;#1;
            case(c)
              0:;
              2: a=t;
              3: w=0;
              4: a=0;
              default: $fatal(1,"unexpected command");
            endcase
            #1;clk=0;#1;
        end
    endtask
    initial begin
        good=0;bad=0;none=0;drop=0;cuts=0;
        finished=0;launched=0;withdraw=0;
        for (i=0;i<256;i=i+1) for(j=0;j<256;j=j+1) begin
            w=i[7:0];a=j[7:0];tag=known(a);boot();
            if(a!=0 && tag==0)begin
                if(!malformed || command || present || reason)$fatal(1,"alias");
                grant=0;take=0;tick();grant=1;take=1;tick();
                if(w!==i[7:0]||a!==j[7:0]||command||issue||present||ready||reason)$fatal(1,"escaped quarantine");
                bad=bad+1;
            end else if(w==0 && a==0)begin
                tick();if(ready||present||reason)$fatal(1,"idle");none=none+1;
            end else begin
                if(malformed)$fatal(1,"false lock");
                if(a==0)tag=8;
                // Force a delay in closure observation. A full receipt
                // from before reboot can still complete the source clear.
                if(w!=0 && a!={tag,tag})begin
                    quiet=0;#1;tick();tick();
                    if(command||!pending||acknowledged)$fatal(1,"quiet bypass");
                    quiet=1;#1;
                end
                for(k=0;k<6;k=k+1)begin
                    if(command==4 || (w!=0 && present))$fatal(1,"held take");
                    tick();
                end
                if(!present || reason!==tag || w!=0 || command)$fatal(1,"no receipt");
                take=0;#1;tick();take=1;#1;
                if(command!=4)$fatal(1,"pickup ignored");
                tick();tick();
                if(a||w||ready||present||reason||command)$fatal(1,"stale grant after read");
                grant=0;#1;tick();
                if(!ready||issue)$fatal(1,"cannot rearm");
                good=good+1;
            end
        end
        // Cut every possible subset of both cleanup writes. An interrupted
        // collection may re-present a receipt, but cannot change its label.
        for(q=0;q<4;q=q+1) for(m=0;m<256;m=m+1)begin
            tag=1<<q;w=255;a={tag,tag};boot();
            if(command!=3)$fatal(1,"missing drop");
            w=w&~m[7:0];boot();tick();tick();
            if(!present || reason!=tag)$fatal(1,"drop changed identity");
            take=0;#1;tick();take=1;#1;
            if(command!=4)$fatal(1,"take");
            a=a&~m[7:0];boot();tick();tick();
            if(a==0?(present||reason):(!present||reason!=tag))$fatal(1,"wrong receipt");
            cuts=cuts+2;
        end
        $display("cold %0d %0d %0d",good,bad,none);
        $display("cleanup %0d",cuts);
        $finish;
    end
endmodule
