`include "format.svh"
// Test only. Use the ordinary front counter in recovery mode to check
// all lower-half weights, including zero and partial final diagonals.
module halve #(parameter integer BITS=32)(
    input wire clk,reset_n,
    input wire [2:0] m, input wire [6:0] ks,
    input wire [7:0] a,b, input wire [8:0] endpoint,T,L,
    output wire complete, output wire [32:0] weight
);
    wake_block_t window;
    always @* begin
        window='0;window.kind=12;window.p=m;window.rows[39:33]=ks;
        window.width=a;window.trays=b;window.x=L;window.y=T;window.rows[70:62]=endpoint;
    end
    front #(.BITS(BITS),.LANES(1)) probe(
        .clk(clk),.reset_n(reset_n),.run(1'b0),.late_spare(1'b0),.seek(1'b1),
        .window(window),.seek_last(complete),.seek_value(weight),
        .emit(),.item(),.final_tick(),.section());
endmodule
