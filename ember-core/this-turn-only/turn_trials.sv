// Three isolated copies see one running writer. Each journal survives reset.
// Lane 0 completes normally. Lanes 1 and 2 lose power at the first HALT.
// Only lane 2 receives a fresh grant for the following turn.
module turn_trials(
    input wire clk,reset_n,run_core,
    input wire [2:0] powered,
    input wire [5:0] controls,
    input wire fused, input wire [31:0] seed,
    input wire [15:0] prompt_length,output wire [15:0] prompt_address,
    input wire [8:0] prompt_value,
    output wire [15:0] embedding_address,input wire [31:0] embedding,
    output wire [22:0] coeff_address,input wire [127:0] coefficient,
    output wire [17:0] curve_address,exp_address,
    input wire [48:0] curve_lo,curve_hi,exp_lo,exp_hi,
    output wire halted,trap,choice_valid,
    output wire [8:0] choice,
    output wire [2:0] ready,active,locked,grants,wr,requests,shown,bad,
    output wire [15:0] word0,word1,word2
);
    whole_ember core(.clk(clk),.reset_n(reset_n && run_core),.fused(fused),
        .seed(seed),.prompt_length(prompt_length),.prompt_address(prompt_address),
        .prompt_value(prompt_value),.embedding_address(embedding_address),.embedding(embedding),
        .coeff_address(coeff_address),.coefficient(coefficient),.curve_address(curve_address),
        .exp_address(exp_address),.curve_lo(curve_lo),.curve_hi(curve_hi),
        .exp_lo(exp_lo),.exp_hi(exp_hi),.halted(halted),.trap(trap),
        .choice_valid(choice_valid),.choice(choice),
        .pc(),.token(),.time_index(),.job(),.col(),.stage(),.write_pair(),
        .write_logit(),.score_address(),.score(),.hidden_out(),.cell_out(),
        .sums(),.gates(),.top_id(),.kept(),.draw(),.generated());
    wire [15:0] journal[0:2];
    assign word0=journal[0];assign word1=journal[1];assign word2=journal[2];
    genvar i;
    generate for(i=0;i<3;i=i+1)begin: docks
        reg [15:0] nv=16'h1420;
        assign journal[i]=nv;
        wire [20:0] label_now;
        wire [15:0] wd;
        wire on=powered[i] && reset_n;
        // Direct connection with one registered source label per frame.
        // No buffered traffic in this fixture. Delayed mail is tested separately.
        reg [20:0] label;
        reg tagged_frame;
        always @(posedge clk or negedge on)begin
            if(!on)begin label<=0;tagged_frame<=0;end
            else if(!active[i])tagged_frame<=0;
            else if(!tagged_frame)begin label<=label_now;tagged_frame<=1;end
        end
        turn_guard gate(.clk(clk),.reset_n(on),.command(controls[2*i+:2]),
            .end_now(1'b0),.readable(1'b1),.done(wr[i]),.fence(8'd0),.journal(nv),
            .write_nv(wr[i]),.write_data(wd),.ready(ready[i]),.live(active[i]),
            .credit(grants[i]),.locked(locked[i]),.ask(requests[i]),.show_card(shown[i]),
            .source_label(label_now),.phase(),.rx_label(label),
            .valid(choice_valid),.halted(halted),.trap(trap),.piece(choice));
        always @(posedge clk)if(wr[i])nv<=wd;
        assign bad[i]=nv[0] || nv[15:5]!=11'h0a1 ||
             (wr[i] && (wd!=nv+16'd2 || wd[0])) ||
             (active[i] && tagged_frame && label!=label_now);
    end endgenerate
endmodule
