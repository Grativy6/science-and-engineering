// Symbolic boot + two adjacent slots. The reference is written as
// independent phase predicates and uses the actual fixed program truth table.
module check(input wire clk, proposal, owner_manifest_bit,slot_current,owner_grant,stop,
             input wire [1:0] private_cue,output wire bad);
    reg [7:0] k=0;
    wire rst_n=k!=0;
    wire report,review,spend;
    made_this_turn dut(.*);
    localparam [127:0] TAG=128'h504543414e2d454d4245522d31e13124;
    wire boot=k>0 && k<=128;
    wire word=TAG[128-k];
    wire eligible=slot_current && !stop && !owner_grant;
    wire permit=slot_current && !stop && owner_grant;
    reg mismatch,armed,captured,routed,approved,committed;
    always @(posedge clk)begin
        k<=k+1;
        if(!rst_n)begin
            mismatch<=0;armed<=0;captured<=0;routed<=0;approved<=0;committed<=0;
        end
        if(boot && word!=owner_manifest_bit)mismatch<=1;
        if(k==129 || k==135)armed<=!mismatch && eligible;
        if(k==130 || k==136)captured<=armed && eligible && private_cue==1 && proposal;
        if(k==131 || k==137)routed<=captured && eligible;
        if(k==132 || k==138)approved<=routed && permit;
        if(k==133 || k==139)committed<=approved && permit;
    end
    wire r=(k==132 || k==138) && routed;
    wire s=(k==133 || k==139) && approved && permit;
    wire out=(k==134 || k==140) && committed;
    assign bad=k!=0 && (report!=(boot?word:(r||out)) || review!=r || spend!=s);
endmodule

// Outside Capture, even arbitrary changes in the proposal line must be
// invisible. Both copies see the same trusted controls and model.
module pair(input wire clk,a,b,owner_manifest_bit,slot_current,owner_grant,stop,
            input wire [1:0] private_cue,output wire bad);
    reg [7:0] k=0;
    always @(posedge clk)k<=k+1;
    wire rst_n=k!=0;
    wire at_source=k==130 || k==136;
    wire [2:0] x,y;
    made_this_turn p(clk,rst_n,a,x[2],owner_manifest_bit,slot_current,owner_grant,stop,private_cue,x[1],x[0]);
    made_this_turn q(clk,rst_n,at_source?a:b,y[2],owner_manifest_bit,slot_current,owner_grant,stop,private_cue,y[1],y[0]);
    assign bad=rst_n && x!=y;
endmodule
