// Symbolic check. A digit is a four-lane binary signal.
// These masks come from the independent 64-column projection checker.
module check_byte(input wire [63:0] window, output wire bad);
    wire [7:0] result,expected;
    fold_byte adapter(window,result);
    `include "test/rows.vh"
    assign bad=(result!=expected);
endmodule
