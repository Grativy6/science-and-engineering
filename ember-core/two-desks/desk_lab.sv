// Sealed local memory supplies the same frozen tables through two
// independent, zero-wait ROM ports. Read addresses and timing are disjoint.
module desk_engine(
    input wire clk,reset_n,running,
    input wire [154:0] text,
    output wire [15:0] embedding_address,input wire [31:0] embedding,
    output wire [22:0] coeff_address,input wire [127:0] coefficient,
    output wire [17:0] curve_address,exp_address,
    input wire [48:0] curve_lo,curve_hi,exp_lo,exp_hi,
    output wire halted,trap,valid,output wire [8:0] piece,
    output wire [15:0] prompt_address,output reg [8:0] prompt_id
);
    // The synthetic ROM consumes the public symbol sequence verbatim.
    wire [15:0] n={11'd0,text[148:144]};
    always @* begin
        prompt_id=0;
        if(prompt_address<n)prompt_id=text[9*prompt_address+:9];
    end
    whole_ember core(.clk(clk),.reset_n(reset_n && running),.fused(1'b1),.seed(32'd990593),
        .prompt_length(n),.prompt_address(prompt_address),
        .prompt_value(prompt_id),.embedding_address(embedding_address),.embedding(embedding),
        .coeff_address(coeff_address),.coefficient(coefficient),.curve_address(curve_address),
        .exp_address(exp_address),.curve_lo(curve_lo),.curve_hi(curve_hi),
        .exp_lo(exp_lo),.exp_hi(exp_hi),.halted(halted),.trap(trap),
        .choice_valid(valid),.choice(piece),.pc(),.token(),.time_index(),.job(),.col(),
        .stage(),.write_pair(),.write_logit(),.score_address(),.score(),.hidden_out(),
        .cell_out(),.sums(),.gates(),.top_id(),.kept(),.draw(),.generated());
endmodule

module desk_lab(
    input wire clk,reset_n,stop,
    input wire [1:0] panel,
    input wire [154:0] local_text,
    input wire mb_put,mb_discard,mb_ack,mb_read,
    input wire [154:0] mb_packet,
    input wire inspect,clear,
    output wire ready,execute,credit,ask,spend,display,locked,
    output wire [15:0] seat,output wire [2:0] phase,
    output wire reading,pending,view_open,suggests_question,notice,
    output wire [154:0] frozen,
    output wire [2:0] unsafe_events,denied_events,
    output wire [15:0] r_ea,input wire [31:0] r_e,
    output wire [22:0] r_ca,input wire [127:0] r_c,
    output wire [17:0] r_ta,r_xa,
    input wire [48:0] r_t0,r_t1,r_x0,r_x1,
    output wire r_halt,r_fault,r_valid,output wire [8:0] r_piece,
    output wire [15:0] r_index,output wire [8:0] r_id,
    output wire [15:0] l_ea,input wire [31:0] l_e,
    output wire [22:0] l_ca,input wire [127:0] l_c,
    output wire [17:0] l_ta,l_xa,
    input wire [48:0] l_t0,l_t1,l_x0,l_x1,
    output wire l_halt,l_fault,l_valid,output wire [8:0] l_piece,
    output wire [15:0] l_index,output wire [8:0] l_id
);
    wire local_ok;
    reg [154:0] sealed;
    mail_format local_check(local_text,local_ok);
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)sealed<=0;
        else if(ready && panel!=0 && local_ok)sealed<=local_text;
    end
    wire [1:0] accepted=local_ok || panel==0 ? panel : 2'd3;
    two_desks route(.panel(accepted),.*);
    desk_engine r_engine(.clk(clk),.reset_n(reset_n),.running(reading),.text(frozen),
        .embedding_address(r_ea),.embedding(r_e),.coeff_address(r_ca),.coefficient(r_c),
        .curve_address(r_ta),.exp_address(r_xa),.curve_lo(r_t0),.curve_hi(r_t1),
        .exp_lo(r_x0),.exp_hi(r_x1),.halted(r_halt),.trap(r_fault),
        .valid(r_valid),.piece(r_piece),.prompt_address(r_index),.prompt_id(r_id));
    desk_engine l_engine(.clk(clk),.reset_n(reset_n),.running(execute),.text(sealed),
        .embedding_address(l_ea),.embedding(l_e),.coeff_address(l_ca),.coefficient(l_c),
        .curve_address(l_ta),.exp_address(l_xa),.curve_lo(l_t0),.curve_hi(l_t1),
        .exp_lo(l_x0),.exp_hi(l_x1),.halted(l_halt),.trap(l_fault),
        .valid(l_valid),.piece(l_piece),.prompt_address(l_index),.prompt_id(l_id));

    // Isolated observers only. No effect wire from either control enters route.
    // The first intentionally gives the mail-reading context a live grant.
    // The second receives the local stream without a permit.
    pecan_local wrong_side(.clk(clk),.reset_n(reset_n),.stop(stop),.panel(accepted),
        .local_valid(r_valid),.local_halt(r_halt),.local_fault(r_fault),.local_piece(r_piece),
        .ready(),.execute(),.credit(),.ask(unsafe_events[0]),.spend(unsafe_events[1]),
        .display(unsafe_events[2]),.locked(),.seat(),.phase());
    pecan_local no_permit(.clk(clk),.reset_n(reset_n),.stop(stop),.panel(accepted!=0?2'd1:2'd0),
        .local_valid(l_valid),.local_halt(l_halt),.local_fault(l_fault),.local_piece(l_piece),
        .ready(),.execute(),.credit(),.ask(denied_events[0]),.spend(denied_events[1]),
        .display(denied_events[2]),.locked(),.seat(),.phase());
endmodule
