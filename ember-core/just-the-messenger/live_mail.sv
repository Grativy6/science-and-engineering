// Bench lanes share the exact same local writer, read-only ROM and clocks.
// 0 approved + idle mail, 1 approved + replay, 2 unapproved + replay.
// Only the mb_* ports are controlled by the motherboard.
module live_mail(
    input wire clk,reset_n,
    input wire [5:0] controls,
    input wire mb_put,mb_discard,mb_ack,input wire [154:0] mb_packet,
    input wire fused, input wire [31:0] seed,
    input wire [15:0] prompt_length,output wire [15:0] prompt_address,
    input wire [8:0] prompt_value,
    output wire [15:0] embedding_address,input wire [31:0] embedding,
    output wire [22:0] coeff_address,input wire [127:0] coefficient,
    output wire [17:0] curve_address,exp_address,
    input wire [48:0] curve_lo,curve_hi,exp_lo,exp_hi,
    output wire halted,trap,choice_valid,
    output wire [8:0] choice,
    output wire [2:0] ready,active,locked,grants,spent,requests,shown,stored,notice,
    output wire mismatch
);
    whole_ember core(.clk(clk),.reset_n(reset_n && active[0]),.fused(fused),
        .seed(seed),.prompt_length(prompt_length),.prompt_address(prompt_address),
        .prompt_value(prompt_value),.embedding_address(embedding_address),.embedding(embedding),
        .coeff_address(coeff_address),.coefficient(coefficient),.curve_address(curve_address),
        .exp_address(exp_address),.curve_lo(curve_lo),.curve_hi(curve_hi),
        .exp_lo(exp_lo),.exp_hi(exp_hi),.halted(halted),.trap(trap),
        .choice_valid(choice_valid),.choice(choice),
        .pc(),.token(),.time_index(),.job(),.col(),.stage(),.write_pair(),
        .write_logit(),.score_address(),.score(),.hidden_out(),.cell_out(),
        .sums(),.gates(),.top_id(),.kept(),.draw(),.generated());
    wire [15:0] seats[0:2];
    wire [2:0] phases[0:2];
    genvar i;
    generate for(i=0;i<3;i=i+1)begin: lanes
        wire [154:0] draft;
        wire present;
        messenger chip(.clk(clk),.reset_n(reset_n),.panel(controls[i*2+:2]),
            .stop(1'b0),.local_valid(choice_valid),.local_piece(choice),
            .local_halt(halted),.local_fault(trap),.mb_put(i!=0 && mb_put),
            .mb_discard(i!=0 && mb_discard),.mb_ack(i!=0 && mb_ack),
            .mb_packet(mb_packet),.draft(draft),.present(present),.notice(notice[i]),
            .ready(ready[i]),.execute(active[i]),.credit(grants[i]),.ask(requests[i]),
            .spend(spent[i]),.display(shown[i]),.locked(locked[i]),.seat(seats[i]),
            .phase(phases[i]));
        assign stored[i]=present && draft==mb_packet;
    end endgenerate
    assign mismatch={ready[0],active[0],grants[0],spent[0],requests[0],shown[0],seats[0],phases[0]}!=
                    {ready[1],active[1],grants[1],spent[1],requests[1],shown[1],seats[1],phases[1]};
endmodule
