// Actual controller, MAC, activation, memory and sampler with synthetic
// read-only inputs. The chosen path produces a nonzero hidden value at
// first-layer row 1. Layer two and token 1 read row 0 instead.
module bank_probe(
    input wire clk,reset_n,fused,input wire [15:0] length,
    input wire [3:0] fault,
    output wire [255:0] debug_pair,output wire [511:0] pins,output wire flagged,age_bad,
    output wire [11:0] filled,output wire [1:0] position,
    output wire [15:0] step,output wire [11:0] job,col,
    output wire [4:0] stage,output wire [7:0] pc,
    output wire [11:0] hrow,crow,output wire hbank,cbank,
    output wire [12:0] addr,output wire we,ack_h,ack_c,physical_h,physical_c,
    output wire [31:0] operand,previous,hread,cread,
    output wire use_new,use_prev,use_cell,advance,output wire halted,trap,valid,
    output wire [8:0] choice,score_id,top_id,output wire [31:0] score,
    output wire score_wr,output wire [31:0] hh,cc
);
    localparam integer L2=1284*1422, HEAD=L2+1208*2494;
    wire [22:0] coefficient_index;
    wire [17:0] curve_address,exp_address;
    wire [127:0] terms=coefficient_index==1558 || coefficient_index==L2 ?
        {32'b0,32'h3f800000,64'b0} : coefficient_index==HEAD ?
        {64'b0,32'h3f800000,32'b0}:128'b0;
    wire [48:0] tail=curve_address==0?49'd140737488355328:49'd70368744177664;
    wire [15:0] prompt_address,embedding_address;
    wire [8:0] token,kept;
    wire [7:0] generated;
    wire [31:0] draw;
    wire [127:0] sums,gates;
    whole_ember engine(.clk(clk),.reset_n(reset_n),.fused(fused),.seed(32'd1),
        .prompt_length(length),.prompt_address(prompt_address),.prompt_value(9'd1),
        .embedding_address(embedding_address),.embedding(32'd0),
        .coeff_address(coefficient_index),.coefficient(terms),
        .curve_address(curve_address),.exp_address(exp_address),
        .curve_lo(tail),.curve_hi(tail),.exp_lo(49'd281474976710656),.exp_hi(49'd281474976710656),
        .pc(pc),.halted(halted),.trap(trap),.token(token),.time_index(step),.job(job),.col(col),
        .stage(stage),.write_pair(we),.write_logit(score_wr),.score_address(score_id),
        .score(score),.hidden_out(hh),.cell_out(cc),.sums(sums),.gates(gates),
        .choice_valid(valid),.choice(choice),.top_id(top_id),.kept(kept),.draw(draw),
        .generated(generated),.fault(fault));
    assign pins={prompt_address,embedding_address,coefficient_index,curve_address,exp_address,
        pc,halted,trap,token,step,job,col,stage,we,score_wr,score_id,score,hh,cc,
        valid,choice,top_id,kept,draw,generated};
    // Both four-word internal diagnostic outputs are compared separately.
    assign debug_pair={sums,gates};
    assign operand=engine.vector;
    assign previous=engine.previous;
    assign hread=engine.hread;assign cread=engine.cread;
    assign hrow=engine.mem.ix;assign hbank=engine.mem.read_bank;
    assign crow=job<2492 ? job:0;assign cbank=engine.mem.prior;
    assign addr=engine.mem.wr;
    assign physical_h=engine.mem.wh;assign physical_c=engine.mem.wc;
    assign ack_h=fault==9?we:physical_h;
    assign ack_c=physical_c;
    assign use_prev=stage==1 && engine.recurrent && engine.h_enabled;
    assign use_new=stage==1 && !engine.recurrent && job>=1284;
    assign use_cell=stage==6 && engine.c_enabled;
    assign advance=stage==0 && engine.cpu_wr && engine.io==3;
    wire request=we;
    wire [12:0] write_addr=addr;
    wire failed,missing;
    bank_guard exact(.bad_now(flagged),.lost(failed),.*);
    bank_guard #(.EXACT(0)) ages(.bad_now(age_bad),.lost(missing),.filled(),.position(),.*);
endmodule
