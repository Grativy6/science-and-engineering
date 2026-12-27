`include "format.svh"
// Production-facing wrapper. All inputs other than a request are trusted.
// Only visible, held and word are routed to the recipient. The testbench
// can inspect the timing wires, which must stay private.
module first_light #(parameter integer BITS=32)(
    input wire clk,reset_n,bound,stop,request,confirm,
    input wire [3:0] code,owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,write_done,
    input wire [BITS-1:0] saved,offer,
    output wire write_enable,old_enabled,output wire [BITS-1:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word,
    output wire decoded,failed,output reg armed,
    output wire match_here,finished,output wire [2:0] stage,output wire [3:0] section
);
    wake_block_t item;
    wake_fields_t cert;
    wire emit;
    wire [4:0] phase;
    wire start=stage==0;
    wire [BITS-1:0] key=saved==0?offer:saved;
    wire binding=bound && (saved!=0 || source_bound);
    walk #(.BITS(BITS)) scanner(
        .clk(clk),.reset_n(reset_n),.start(start),.emit(emit),.item(item),
        .finished(finished),.phase(phase),.section(section));
    resolve #(.BITS(BITS)) decoder(
        .clk(clk),.reset_n(reset_n),.start(start),.bound(binding),.stop(stop),
        .key(key),.emit(emit),.finished(finished),.item(item),.cert(cert),
        .match_here(match_here),.valid(decoded),.failed(failed),.stage(stage));
    wire awake=reset_n && decoded;
    // Do not carry a held proposal/confirmation across power-up.
    always @(posedge clk or negedge awake)begin
        if(!awake)armed<=0;
        else if(!armed && binding && !stop && !request && !confirm)armed<=1;
    end
    arithmetic_reader #(.BITS(BITS)) gate(
        .clk(clk),.reset_n(awake),.bound(bound),.stop(stop),.request(request),
        .confirm(confirm),.code(code),.owner_code(owner_code),.permit(permit),
        .allow_capacity(allow_capacity),.allow_move(allow_move),
        .source_quiet(source_quiet),.source_bound(source_bound),.write_done(write_done),
        .saved(saved),.offer(offer),.origin(cert.origin[BITS-1:0]),.width(cert.width),
        .rel(cert.rel),.capacity(cert.capacity),.mode(cert.mode),.p(cert.p),.q(cert.q),
        .x(cert.x),.y(cert.y),.start_trays(cert.trays),.last(cert.last),.aa(cert.aa),
        .bb(cert.bb),.ranges(cert.ranges),.write_enable(write_enable),.old_enabled(old_enabled),
        .new_word(new_word),.private_count(private_count),.private_capacity(private_capacity),
        .visible(visible),.held(held),.word(word));
endmodule
