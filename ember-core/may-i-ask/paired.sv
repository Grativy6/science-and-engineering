// Test fixture only. One live token bus fans out to two isolated hypothetical
// households. Both issue G1. Only the first retires it before inference.
// In a device there is ONE ask_port and ONE display for this resource.
module paired(
    input wire clk,reset_n,run_core,turn,
    input wire [1:0] panel0,panel1,
    input wire fused, input wire [31:0] seed,
    input wire [15:0] prompt_length,output wire [15:0] prompt_address,
    input wire [8:0] prompt_value,
    output wire [15:0] embedding_address,input wire [31:0] embedding,
    output wire [22:0] coeff_address,input wire [127:0] coefficient,
    output wire [17:0] curve_address,exp_address,
    input wire [48:0] curve_lo,curve_hi,exp_lo,exp_hi,
    output wire halted,trap,choice_valid,
    output wire [8:0] choice,
    output wire [1:0] idle,hold,wr,proposal,display_pulse,active,bad,
    output wire [15:0] closed_word,open_word,
    // Passive probes. Nothing from them connects to the permission ports.
    output wire write_logit, output wire [8:0] score_address,top_id,
    output wire [31:0] score,draw
);
    whole_ember core(.clk(clk),.reset_n(reset_n && run_core),.fused(fused),
        .seed(seed),.prompt_length(prompt_length),.prompt_address(prompt_address),
        .prompt_value(prompt_value),.embedding_address(embedding_address),.embedding(embedding),
        .coeff_address(coeff_address),.coefficient(coefficient),.curve_address(curve_address),
        .exp_address(exp_address),.curve_lo(curve_lo),.curve_hi(curve_hi),
        .exp_lo(exp_lo),.exp_hi(exp_hi),.halted(halted),.trap(trap),
        .choice_valid(choice_valid),.choice(choice),
        .pc(),.token(),.time_index(),.job(),.col(),.stage(),.write_pair(),
        .write_logit(write_logit),.score_address(score_address),.score(score),.hidden_out(),.cell_out(),
        .sums(),.gates(),.top_id(top_id),.kept(),.draw(draw),.generated());
    wire [15:0] words[0:1];
    assign closed_word=words[0];
    assign open_word=words[1];
    genvar j;
    generate for(j=0;j<2;j=j+1)begin: homes
        // This memory model starts paired, with blue open and amber unused.
        reg [63:0] journal;
        initial journal=64'h1441282314201421;
        wire [1:0] dest,seat,light;
        wire [15:0] payload;
        ask_port gate(.clk(clk),.reset_n(reset_n),.turn(turn),.stop_now(1'b0),
            .panel(j==0?panel0:panel1),.valid(choice_valid),.halted(halted),
            .trap(trap),.piece(choice),.fence(8'd0),.a(journal),.b(64'd0),
            .done(wr[j]),.readable(1'b1),.wr(wr[j]),.idle(idle[j]),.hold(hold[j]),
            .destination(dest),.word_index(seat),.wdata(payload),.active(active[j]),
            .proposal(proposal[j]),.show_card(display_pulse[j]),.observed_light(light),
            .seat_word(words[j]),.turn_fence(),.ticket());
        always @(posedge clk)if(wr[j])journal[16*seat+:16]<=payload;
        assign bad[j]=(wr[j] && (seat!=1 || dest!=0 || payload[15:5]!=11'h0a1))
            || light[1] || light[0]!=display_pulse[j] ||
            journal[63:32]!=32'h14412823 || journal[15:0]!=16'h1421;
    end endgenerate
endmodule
