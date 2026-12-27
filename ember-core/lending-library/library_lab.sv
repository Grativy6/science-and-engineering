// Test fixture: one Ember pair plus four isolated instances of the
// same library. The same live local ASK proposes a review to each one.
// No recipe number or permission field comes from a language token.
module library_lab(
    input wire [2:0] book,admin,
    input wire [4:0] measured_four,
    input wire [3:0] slot,
    input wire [9:0] fact,
    input wire [5:0] mask,
    input wire revoke_last,
    output wire [3:0] free,waiting,fault,released,
    output wire [39:0] pack_out,denied_out,waybill_out,revoked_out,
    output wire bad,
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
    // The numerical learner and the capture port are the ones used in
    // Three Bits Home. Its raw debug planner is not an alternative output.
    desk_lab actor(.*);
    wire [2:0] candidate,preview,checked_data;
    wire writing,learner_fault;
    reg [2:0] learned;
    initial learned=0;
    tray_rule rule(.snapshot(frozen),.value(candidate));
    tray_shelf learner(.clk(clk),.reset_n(reset_n),.command(book),.candidate(candidate),
        .measured_four(measured_four),.retained(learned),.done(1'b1),.write(writing),
        .data(checked_data),.preview(preview),.ready(),.locked(learner_fault),.phase());
    always @(posedge clk)if(writing)learned<=checked_data;

    wire [3:0] mismatch;
    wire [39:0] selected[0:3];
    genvar j;
    generate for(j=0;j<4;j=j+1)begin: libraries
        wire [2:0] purpose=j==0?3'd0:3'd3;
        wire [2:0] controls=(j==3 && revoke_last)?3'd4:admin;
        // B lacks the courier right on the capacity. D initially has it
        // and loses it at the very last release edge.
        wire [5:0] effective=(slot==0 && (j==1 || (j==3 && revoke_last))) ?
                               mask & 6'h37 : mask;
        wire [5:0] strobe;
        wire [239:0] outputs;
        wire [2:0] named;
        fact_library desk(.clk(clk),.reset_n(reset_n),.stop(stop),.request(ask),
            .requested_tool(purpose),.panel(controls),.confirmed_tool(purpose),
            .id(slot),.value(fact),.rights(effective),.verified_capacity(learned),
            .nv_done(1'b1),.ready(free[j]),.pending(waiting[j]),.held(fault[j]),
            .named_tool(named),.pulse(strobe),.ports(outputs));
        assign released[j]=strobe[purpose];
        assign selected[j]=outputs[40*purpose+:40];
        assign mismatch[j]=(|(strobe & ~(6'd1<<purpose))) ||
             |(outputs & ~({200'd0,{40{1'b1}}}<<(40*purpose))) ||
             (!strobe[purpose] && selected[j]!=0) || (waiting[j] && named!=purpose);
    end endgenerate
    assign pack_out=selected[0];assign denied_out=selected[1];
    assign waybill_out=selected[2];assign revoked_out=selected[3];
    assign bad=learner_fault || (|mismatch);
endmodule
