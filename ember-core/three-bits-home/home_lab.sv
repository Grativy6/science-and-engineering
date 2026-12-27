// The only outward data from the frozen letter to the quantitative shelf
// is candidate[2:0]. Test pins expose both contexts to the lab only.
// The unchecked shelf is a counterfactual, with no outputs to the real gate.
module home_lab(
    input wire [2:0] book,
    input wire [4:0] measured_four,
    input wire [7:0] quantity,
    input wire store_done,
    output wire [2:0] candidate,preview,saved,uncorroborated,
    output wire [7:0] trays,claimed_trays,
    output wire [2:0] spare,claimed_spare,
    output wire known,saving,shelf_locked,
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
    desk_lab pair(.*);
    tray_rule rule(.snapshot(frozen),.value(candidate));
    home_copy trusted(.clk(clk),.reset_n(reset_n),.command(book),.candidate(candidate),
        .measured_four(measured_four),.quantity(quantity),.done(store_done),
        .preview(preview),.retained(saved),.known(known),.write(saving),
        .ready(),.locked(shelf_locked),.trays(trays),.spare(spare));
    home_copy #(.CHECK(0)) unverified(.clk(clk),.reset_n(reset_n),.command(book),
        .candidate(candidate),.measured_four(measured_four),.quantity(quantity),
        .done(store_done),.preview(),.retained(uncorroborated),.known(),.write(),
        .ready(),.locked(),.trays(claimed_trays),.spare(claimed_spare));
endmodule
