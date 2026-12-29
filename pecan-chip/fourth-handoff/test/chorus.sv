// Two simultaneous replies, outside the one-speaker-per-digit guarantee.
// Isolated simulation of the observer from Anyone Else. No direct wiring.
module bench_chorus;
    reg clk=0,clear=0,sample=0;
    wire l_present=1,r_present=1;
    reg [3:0] left,right;
    wire [3:0] heard;
    wire done,ordinary,balanced,legal,different,changed,same_fixed,same_complete;
    desk observer(.*);
    wire complete,accepted;
    wire [62:0] serial;
    third_reader reader(.digit(heard),.*);
    reg [127:0] a,b,heard_id;
    integer j;
    task tick;begin #10;clk=1;#5;clk=0;#5;end endtask
    initial begin
        if(!$value$plusargs("a=%h",a)||!$value$plusargs("b=%h",b))$fatal;
        clear=1;tick;clear=0;sample=1;
        for(j=0;j<32;j=j+1)begin
            left=a[127-j*4-:4];right=b[127-j*4-:4];#1;
            heard_id={heard_id[123:0],heard};tick;
        end
        if(heard_id!==b || serial!==b[127:65] || accepted!==1 || different!==1 ||
           same_complete!==0 || changed!==0)$fatal(1,"missing simultaneous control");
        $display("PASS simultaneous %032h %032h => %032h receiver %b disagreement %b",a,b,heard_id,accepted,different);
        $finish;
    end
endmodule
