`include "format.svh"
// Test points on the private bus. These wires do not belong to the card output.
module inspect #(parameter integer BITS=32)(
    input wire clk,reset_n,start,
    output wire emit,finished,possible,
    output wire [4:0] phase,output wire [3:0] section,kind,last,
    output wire [7:0] width,trays,output wire [2:0] p,q,
    output wire [8:0] x,y,span,output wire [10:0] slots,
    output wire [35:0] a,b,output wire [111:0] rows
);
    wake_block_t item;
    walk #(.BITS(BITS)) scan(.clk(clk),.reset_n(reset_n),.start(start),
        .emit(emit),.item(item),.finished(finished),.phase(phase),.section(section));
    assign {kind,p,q,x,y,trays,width,last,a,b,rows,slots,span,possible}=item;
endmodule
