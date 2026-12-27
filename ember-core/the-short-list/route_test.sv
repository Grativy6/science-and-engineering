// The shadow accepts the claimed sender as if it were a live source.
// Only the real guard is wired to first_light. No input enables a bypass.
module route_test #(parameter integer BITS=32)(
    input wire clk,reset_n,window,policy,stop,valid,confirm,
    input wire [1:0] source_port,sender,
    input wire [2:0] destination,
    input wire [3:0] action,owner_code,
    input wire [BITS-1:0] saved,
    output wire request,shadow,armed,visible,held,failed,writing,
    output wire [15:0] word,
    output wire [1:0] step
);
    next_receipt filter(clk,reset_n,armed,window,policy,stop,valid,
                         source_port,sender,destination,action,request,step);
    next_receipt names_only(clk,reset_n,armed,window,policy,stop,valid,
                         sender,sender,destination,action,shadow,);
    first_light #(.BITS(BITS)) reader(
        .clk(clk),.reset_n(reset_n),.bound(1'b1),.stop(stop),.request(request),
        .confirm(confirm),.code(4'd2),.owner_code(owner_code),
        .permit({6{policy && window}}),.allow_capacity(1'b0),.allow_move(1'b0),
        .source_quiet(1'b0),.source_bound(1'b0),.write_done(1'b0),
        .saved(saved),.offer({BITS{1'b0}}),.write_enable(writing),.old_enabled(),
        .new_word(),.private_count(),.private_capacity(),.visible(visible),.held(held),
        .word(word),.decoded(),.failed(failed),.armed(armed),.match_here(),
        .finished(),.stage(),.section());
endmodule
