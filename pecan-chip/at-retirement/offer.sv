// The CPU owns this one-entry execution stage. Only a real, aligned
// OFFER can occupy it. A missed deadline aborts instead of waiting for
// another grant. All three event outputs are sampled at the rising edge.
module offer_stage(
    input wire clk, reset_n, active, at_open, at_capture,
    input wire stall, kill, input wire [15:0] instruction,
    output reg held, output wire issue, retire_offer, expired
);
    wire offer=instruction==16'h9000;
    wire live=reset_n && active && !kill;
    assign issue=live && !held && offer && at_open && !stall;
    assign retire_offer=live && held && at_capture && !stall;
    assign expired=live && (held || offer) && !issue && !retire_offer;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)held<=0;
        else held<=issue;
    end
endmodule
