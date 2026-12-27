`include "format.svh"
// Clock-by-clock test access only. The scanner has no external address input.
module phase_probe #(parameter integer BITS=33)(
    input wire clk,reset_n,run,
    output wire finished,checking,live,quick,emit,leaving,
    output wire [2:0] width,output wire [6:0] mask,
    output wire [8:0] f,landing,limit,output wire [2:0] state_id,
    output wire [32:0] length
);
    wake_block_t block;
    skip #(.BITS(BITS)) scan(.clk(clk),.reset_n(reset_n),.run(run),
        .item(block),.finished(finished),.checking(checking),.testing(),
        .quick(quick),.width(width),.caps(mask),.phase_number(f),.emit(emit));
    assign live=checking&&scan.phase_ok;
    assign landing=scan.landing[8:0];
    assign limit=scan.limit[8:0];
    assign state_id=scan.state;
    assign leaving=(scan.state==scan.SETUP && scan.count>=2 && scan.mask<=254) ||
        (checking && (!live || quick)) || (scan.advance && scan.pivot==0);
    assign length=!emit ? 33'd0 : block.kind==14 ? block.rows[32:0] :
                  33'(block.slots)*33'(block.span);
endmodule
