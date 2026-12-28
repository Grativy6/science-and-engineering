// Timing coupon. The input veto is already formed at the trusted boundary.
// This register models only the answer strobe, with eligibility precomputed.
module capture #(parameter integer LAST=865)(
    input wire clk,reset_n,issue,current_veto,eligible,
    input wire [6:0] rights, output reg visible
);
    wire clear;
    last_call #(.LAST(LAST)) fence(clk,reset_n,issue,current_veto,rights,clear);
    always @(posedge clk or negedge reset_n)
        if(!reset_n) visible<=0;
        else visible<=eligible && clear;
endmodule
