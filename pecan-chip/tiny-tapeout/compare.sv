// Pin sequence: reset, 16-byte ticket, arm A, release, 16-byte return,
// present a report from the current A, observe whether the A slot filled.
// Both entire data words are unconstrained. No assumption they match.
module byte_miter(input wire clk,output wire bad,yes,no);
    (* anyconst *) reg [127:0] ticket;
    (* anyconst *) reg [127:0] reply;
    reg [5:0] step=0;
    always @(posedge clk)step<=step+1;
    wire load=step>=1 && step<=16;
    wire checking=step>=20 && step<=35;
    wire [7:0] cmd=load||checking?1:step==17||step==36?2:step==18?11:step==19?19:step==37?35:0;
    wire [7:0] data=load?(ticket>>(8*(16-step))):checking?(reply>>(8*(35-step))):step==17?64:step==36?85:9;
    wire [7:0] roll,wide;
    pecan_tile #(.WIDE(0)) x(cmd,roll,data,,,1'b1,clk,step!=0);
    pecan_tile #(.WIDE(1)) y(cmd,wide,data,,,1'b1,clk,step!=0);
    wire expect_ok=(|ticket) && reply==ticket;
    assign bad=(roll!=wide && step>0) || (step==38 && (roll[0]!=expect_ok || roll[1] || roll[7]));
    assign yes=step==38 && roll[0];
    assign no=step==38 && (|ticket) && !roll[0];
endmodule
