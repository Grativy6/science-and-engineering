`include "format.svh"
// Test-only access to the attempted row before any remaining checks.
module probe #(parameter integer BITS=32)(
    input wire clk,reset_n,run,
    output wire emit,finished,testing,checking,quick,output wire [2:0] width,
    output wire [6:0] caps,output wire [8:0] phase_number,
    output wire [111:0] rows,output wire [10:0] slots
);
    wake_block_t item;
    skip #(.BITS(BITS)) search(
        .clk(clk),.reset_n(reset_n),.run(run),.emit(emit),.item(item),.finished(finished),
        .testing(testing),.checking(checking),.quick(quick),
        .width(width),.caps(caps),.phase_number(phase_number));
    assign rows=item.rows;
    assign slots=item.slots;
endmodule
