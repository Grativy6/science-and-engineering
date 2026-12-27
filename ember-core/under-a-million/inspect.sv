`include "format.svh"
// Private test points only. Freeze the scanner while the fixture selects
// logical members. Three copies here expose one member combinationally.
// The live selector uses the same unpack_stage on three successive edges.
module inspect #(parameter integer BITS=32)(
    input wire clk,reset_n,start,
    input wire [12:0] member,input wire [10:0] probe_slot,
    output wire emit,finished,possible,
    output wire [4:0] phase,output wire [3:0] section,kind,last,
    output wire [7:0] width,trays,output wire [2:0] p,q,
    output wire [8:0] x,y,span,output wire [10:0] slots,
    output wire [35:0] a,b,output wire [111:0] rows,
    output wire group_prefix,leaf_ok,output wire [32:0] extent,output wire [12:0] repeats,output wire [10:0] local_slot
);
    wake_block_t source,raw_group,one,two,final_item,item;
    wire [32:0] remaining1,remaining2;
    walk #(.BITS(BITS)) scan(.clk(clk),.reset_n(reset_n),.start(start),
        .emit(emit),.item(raw_group),.finished(finished),.phase(phase),.section(section));
    wire [12:0] ordinary;
    wire phase_valid;
    wire [32:0] phase_size;
    wake_block_t leaf;
    phase_expand #(.BITS(BITS)) inspect_phase(.packet(raw_group),.index(member[8:0]),
        .result(leaf),.valid(phase_valid),.size(phase_size));
    bundle_count #(.BITS(BITS)) length(.item(raw_group),.repeats(ordinary));
    assign group_prefix=raw_group.kind>=9;
    assign source=group_prefix?leaf:raw_group;
    assign leaf_ok=!group_prefix||phase_valid;
    assign repeats=group_prefix?{4'd0,raw_group.span}:ordinary;
    assign extent=group_prefix?raw_group.rows[32:0]:33'(raw_group.slots)*33'(raw_group.span)*33'(ordinary);
    wire [32:0] ord=33'(member)*33'(source.slots)+33'(probe_slot);
    unpack_stage s1(.src(source),.part(2'd0),.ordinal(ord),.dst(one),.rest(remaining1),.owner(local_slot));
    unpack_stage s2(.src(one),.part(2'd1),.ordinal(remaining1),.dst(two),.rest(remaining2),.owner());
    unpack_stage s3(.src(two),.part(2'd2),.ordinal(remaining2),.dst(final_item),.rest(),.owner());
    assign item=BITS==32?source:final_item;
    assign {kind,p,q,x,y,trays,width,last,a,b,rows,slots,span,possible}=item;
endmodule
