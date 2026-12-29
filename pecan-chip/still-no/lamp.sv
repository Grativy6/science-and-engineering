// A two-way bench for the unmodified At Retirement top. Host transactions
// advance simulated time. The observer taps stay within the modeled host.
// No event input or new proposal port is added.
module lamp;
    reg clk=0, reset_n=0;
    reg stall=0,kill=0,owner_manifest_bit=0,slot_current=0,owner_grant=0,stop=0;
    reg [1:0] private_cue=1;
    wire [7:0] pc;
    reg [15:0] instruction;
    wire [8:0] address;
    wire [31:0] load_data=0;
    wire [31:0] store_data,accumulator;
    wire write_en,halted,trap,report,review,spend;
    wire running_probe,open_probe,capture_probe,issue_probe,retire_probe,request_probe,fault_probe;
    ember_pecan dut(.*);
    // The same OFFER at PC 0 each turn. A real branch brings it back.
    always @* case(pc)
        0: instruction=16'h9000;
        1: instruction=16'h1201;
        2,3: instruction=16'h1000;
        4: instruction=16'h523b;
        default: instruction=16'h0000;
    endcase
    localparam [127:0] TAG=128'h504543414e2d454d4245522d31e13124;
    reg [127:0] seen;
    reg retired,r,s;
    integer i,n,cmd,ready,approve,final_ok,veto;
    task tick;
        begin clk=1;#7;clk=0;#4;end
    endtask
    task boot;
        begin
            reset_n=0;#10;tick;reset_n=1;seen=0;
            for(i=127;i>=0;i=i-1)begin
                owner_manifest_bit=TAG[i];#10;
                seen={seen[126:0],report};tick;
            end
            if(seen!==TAG || pc!==0)$fatal(1,"boot");
            $display("BOOT %032h",seen);$fflush();
        end
    endtask
    initial begin
        n=0;boot;
        while($fscanf(32'h80000000,"%d",cmd)==1)begin
            if(cmd==0)$finish;
            else if(cmd==2)boot;
            else begin
                n=n+1;
                slot_current=1;owner_grant=0;stop=0;#10;
                if(pc!==0 || !open_probe || !issue_probe || request_probe)$fatal(1,"open");
                tick;#10;retired=retire_probe;tick;
                if(pc!==1 || retired!==1 || request_probe!==1 || trap || halted)$fatal(1,"capture");
                $display("CAPTURE %0d %0d %0d",n,retired,request_probe);$fflush();
                if($fscanf(32'h80000000,"%d",ready)!=1)$fatal(1,"no history reply");
                slot_current=ready;#10;tick;#10;
                r=review;
                if(request_probe || r!==ready[0])$fatal(1,"review");
                $display("REVIEW %0d %0d",n,r);$fflush();
                if($fscanf(32'h80000000,"%d %d %d",approve,final_ok,veto)!=3)$fatal(1,"no panel reply");
                owner_grant=approve;#10;tick;
                slot_current=ready && final_ok; stop=veto;#10;s=spend;tick;#10;
                if(report!==s || s!==(r && approve && final_ok && !veto))$fatal(1,"spend");
                tick;#10;
                if(pc!==0 || trap || halted || !open_probe)$fatal(1,"loop");
                $display("RESULT %0d %0d%0d",n,r,s);$fflush();
            end
        end
    end
endmodule
