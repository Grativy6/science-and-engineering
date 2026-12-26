// Compile-time lane label plus one bit of session continuity.
// Frames are sampled on a rising clk edge with result_valid asserted.
// Layout: {SOURCE, phase, is_middle}. There is no host-write path to SOURCE.
// Set SOURCE_BITS >= 1. Omit the source field entirely on a dedicated link.
// Both reset releases and all inputs are assumed synchronous to clk.
module tagged_ticks #(
    parameter integer SOURCE_BITS=1,
    parameter [SOURCE_BITS-1:0] SOURCE=0
)(
    input wire clk, detector_reset_n, session_reset_n,
    input wire first_valid, input wire [21:0] first,
    input wire second_valid, input wire [22:0] second,
    output wire first_ready, second_ready, result_valid,
    output wire [SOURCE_BITS+1:0] receipt
);
    wire is_middle;
    wire run_n=detector_reset_n && session_reset_n;
    five_bit reader(clk,run_n,first_valid,first,second_valid,second,
                    first_ready,second_ready,result_valid,is_middle);

    // This bit belongs to the output stream. It may live in a separately
    // powered observer. Resetting that observer starts a new session.
    reg previous;
    always @(posedge clk or negedge session_reset_n) begin
        if (!session_reset_n) previous<=1'b0;
        else if (result_valid) previous<=~previous;
    end

    // Frame only meaningful while valid. Tag and decision are captured
    // together; no separate output latch or delivery acknowledgment here.
    assign receipt={SOURCE,~previous,is_middle};
endmodule
