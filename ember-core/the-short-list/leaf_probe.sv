`include "format.svh"
// Stop the public clock and walk the private ternary members in test only.
module leaf_probe #(parameter integer BITS=32)(
    input wire clk,reset_n,run,input wire [12:0] index,
    output wire emit,finished,checking,quick,kept,
    output wire [2:0] width,output wire [6:0] caps,
    output wire [8:0] phase_number,output wire [111:0] rows,
    output wire [10:0] slots,output wire [32:0] span,weight,
    output wire [12:0] count
);
    wake_block_t group,leaf;
    wire ok;
    wire [32:0] size;
    skip #(.BITS(BITS)) search(.clk(clk),.reset_n(reset_n),.run(run),.emit(emit),
        .item(group),.finished(finished),.testing(),.checking(checking),.quick(quick),
        .width(width),.caps(caps),.phase_number(phase_number));
    recover #(.BITS(BITS)) expand(.packet(group),.index(index),.valid(ok),.result(leaf),.size(size));
    wire packet=group.kind==14;
    assign count=packet?13'd729:13'd1;
    assign kept=emit && (!packet || ok);
    assign rows=packet?leaf.rows:group.rows;
    assign slots=packet?leaf.slots:group.slots;
    assign span=packet?size:33'(group.span)*33'(group.slots);
    assign weight=packet?group.rows[32:0]:span;
endmodule
