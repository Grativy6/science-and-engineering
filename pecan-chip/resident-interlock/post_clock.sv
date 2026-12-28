// Clock-aware two-domain comparison. Every previous grant can be interrupted
// on any low half. The pulse ends before the following sampled edge.
module post_clock #(parameter integer TEST=0)(
    input wire [15:0] controls,input wire [1:0] dip,output wire violation
);
    reg [1:0] sub=3;
    reg primed=0;
    reg [15:0] s=0;
    always @($global_clock) begin
        sub<=sub+1;
        if(sub==3)begin s<=primed?controls:0;primed<=1;end
    end
    wire clk=sub[1];
    wire connected=primed && s[0];
    wire [1:0] permits=s[2:1] & ~(sub==0 && TEST!=1 ? dip:0);
    wire window=s[3],busy=s[4],launch=s[5];
    wire [1:0] recipient=s[7:6],source=s[9:8],target=s[11:10],report=s[13:12];
    wire arm_key=s[14],notice=s[15],reported_notice=s[1];
    wire [1:0] ticket,correct;
    wire [2:0] situation,ref_s;
    post_permission #(.STYLE(TEST==0?0:2)) dut(.*);
    post_permission #(.STYLE(1)) ref_t(.ticket(correct),.situation(ref_s),.*);
    wire miss=ticket!=correct || situation!=ref_s;
    reg collided=0;
    always @($global_clock)if(sub==1)
        collided<=connected && launch && !arm_key && |ticket && ticket==recipient && correct==0;
    assign violation=primed && (TEST==0 ? miss : TEST==1 ? sub==2 && miss :
        sub==2 && collided && |ticket && !correct);
endmodule
