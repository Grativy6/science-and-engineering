// Deliberately drive the stand-alone controller. Full reader trials are separate.
// Every row after the power cut is a pin reading, including partial repair.
module stories;
    reg clk,sender_up,pecan_up,grant,withdraw,quiet,finished,launched,take;
    reg [7:0] w,a;
    wire ready,reader_reset_n,issue,veto,pending,acknowledged,present,malformed;
    wire [2:0] command;
    wire [7:0] target;
    wire [3:0] reason;
    reason_slot dut(.*);
    integer n,m;
    reg [7:0] mask,goal;
    reg [2:0] c;
    task automatic tick;
        begin
            #1;c=command;goal=target;clk=1;#1;
            if(c==1||c==3)w=goal;
            else if(c==2||c==4)a=goal;
            #1;clk=0;#1;
        end
    endtask
    task automatic show(input integer j);
        begin
            #1;
            $display("%0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",n,m,j,sender_up,w,a,command,target,acknowledged,present,reason,issue);
        end
    endtask
    initial begin
        for(n=1;n<=4;n=n*2) for(m=0;m<=3;m=m+1)begin
            clk=0;sender_up=0;pecan_up=0;grant=0;take=1;withdraw=0;quiet=1;
            finished=0;launched=0;w=0;a=0;#1;
            sender_up=1;pecan_up=1;tick();grant=1;tick();grant=0;tick();tick();
            if(!issue)$fatal(1,"no admission");
            tick();
            if(n==1)begin withdraw=1;#1;withdraw=0;end
            else begin finished=1;launched=(n==2);end
            tick();finished=0;launched=0;tick();
            if(command!=2 || target!=17*n)$fatal(1,"unexpected write");
            show(0);
            mask=(m[0]?8'h0f:8'h00)|(m[1]?8'hf0:8'h00);
            a=target&mask;sender_up=0;pecan_up=0;grant=1;show(1);
            sender_up=1;pecan_up=1;show(2);
            // Hold the sender clear until the same display step on all paths.
            if(!acknowledged)begin tick();tick();end
            if(!acknowledged || w!=255)$fatal(1,"no complete receipt");
            show(3);tick();
            if(!present || command || reason!=(m==0?8:n))$fatal(1,"wrong ready");
            show(4);take=0;tick();take=1;#1;tick();
            if(ready||present||issue||a||w)$fatal(1,"stale consent");
            show(5);
        end
        $finish;
    end
endmodule
