// Closed diagnostic connection. Only the prompt scalar enters this
// miniature test. Tokens are selected on the whole-model RTL, never
// supplied by the host. The ROM function is synthetic and transparent.
module bank_joint(
    input wire clk,main_ok,part_valid,finish,replace,turn,button,owner_live,helper,
    input wire [1:0] part,part_data,
    input wire set_map,invitational,fused,
    input wire [3:0] damage,input wire [1:0] protect,
    input wire [5:0] policy,input wire [18:0] journal,
    output wire [18:0] update,output wire [5:0] show,proposal,effects,
    output wire bound,ready,can_assign,writer_reset_n,launch,match_card,submit_cue,confirm,wr,
    output wire [2:0] flow,phase,
    output wire [1:0] assigned,
    output wire [7:0] draft,
    output wire halted,token_valid,core_trap,trip,checking,address_bad,trap,
    output wire we,suppressed,output wire [11:0] job,output wire [4:0] calculation,
    output wire [8:0] token_id,output wire [15:0] step,
    output wire [31:0] h,c,seen_h,seen_c,calc_h,calc_c
);
    wire [7:0] resident;
    wire closed,load_write;
    wire [2:0] event_out,stage;
    wire [1:0] leased;
    wire [5:0] seen=show;
    wire panel_ok=1,sample_ok=1,durable=1;
    wire [5:0] withdraw=0;
    wire [1:0] recipient=1,work=1,meal=2,cancel_name=0,suggestion=2;
    wire [7:0] enrolled=8'hd9,approved_load=8'h31,draft_a=8'h2a,draft_b=8'h71;
    wire [12:0] tag=13'h1221;
    wire [8:0] helper_piece=9'd2;
    wire back=0,splice=helper;
    writer_port gate(.*);
    wire [22:0] coef;
    wire [15:0] embed_addr;
    wire [17:0] curve_addr,exp_addr;
    wire [127:0] terms;
    diagnostic_rom rom(coef,terms);
    // Sparse address-selected ROM. Zero argument -> sigmoid half.
    // Synthetic nonzero inputs saturate to permit exact arithmetic tests.
    wire [48:0] tail=curve_addr==0?49'd140737488355328:0;
    wire [48:0] mass=exp_addr==0?49'd281474976710656:0;
    wire [11:0] col;
    wire [3:0] fault=(step==0 && job==0 && calculation==10) ?
        (damage==9 ? 9 : damage==5 ? 5 : damage==11 ? 7:0) :
        (damage==10 && job==1284 && col==0 && calculation==1 && step==0) ? 10:
        (damage==14 ? 14:0);
    assign suppressed=we && (fault==9 || fault==5 || fault==7);
    whole_ember engine(.clk(clk),.reset_n(writer_reset_n),.fused(fused),.seed(32'd1),
        .prompt_length(16'd1),.prompt_address(),.prompt_value(invitational?9'd100:9'd101),
        .embedding_address(embed_addr),.embedding(embed_addr==13600?32'h3f800000:32'b0),
        .coeff_address(coef),.coefficient(terms),
        .curve_address(curve_addr),.exp_address(exp_addr),
        .curve_lo(tail),.curve_hi(tail),.exp_lo(mass),.exp_hi(mass),
        .pc(),.halted(halted),.trap(core_trap),.token(),.time_index(step),.job(job),.col(col),
        .stage(calculation),.write_pair(we),.write_logit(),.score_address(),.score(),
        .hidden_out(h),.cell_out(c),.sums(),.gates(),
        .choice_valid(token_valid),.choice(token_id),.top_id(),.kept(),.draw(),
        .generated(),.fault(fault));
    assign seen_h=engine.hread;
    assign seen_c=engine.cread;
    assign calc_h=engine.res[0];
    assign calc_c=engine.cell_v;
    assign checking=engine.checking;
    assign trip=engine.trip;
    wire use_prev=calculation==1 && engine.recurrent && engine.h_enabled;
    wire use_new=calculation==1 && !engine.recurrent && job>=1284;
    wire use_cell=calculation==6 && engine.c_enabled;
    wire end_step=calculation==0 && engine.cpu_wr && engine.io==3;
    bank_guard age(.clk(clk),.reset_n(writer_reset_n),.advance(end_step),.request(we),
        .ack_h(fault==9?we:engine.mem.wh),.ack_c(damage==11?we:engine.mem.wc),
        .write_addr(engine.mem.wr),.use_prev(use_prev),.use_new(use_new),.use_cell(use_cell),
        .hbank(engine.mem.read_bank),.cbank(engine.mem.prior),.hrow(engine.mem.ix),
        .crow(job<2492?job:12'b0),.job(job),.col(col),.bad_now(address_bad),
        .lost(),.filled(),.position());
    assign trap=core_trap || (protect[0] && address_bad) || (protect[1] && trip);
endmodule
