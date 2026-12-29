// Read-only 128-bit nameplate for a specific mask. Identical masks read alike.
// No grant path, helper, challenge bit, or lamp output is driven by the tag.
module mask_badge #(parameter [127:0] SERIAL=0) (
    input wire [7:0] ui_in, uio_in, state_byte,
    input wire ena, rst_n, output wire [7:0] result
);
    wire read_id=ena && rst_n && ui_in[2:0]==6 && uio_in[7:5]==3'b100;
    wire [3:0] digit=SERIAL[{~uio_in[4:0],2'b00}+:4];
    assign result={state_byte[7],read_id ? {3'b101,digit} : state_byte[6:0]};
endmodule
