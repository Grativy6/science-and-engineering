// Yosys exposes the actual flop boundaries (including polarity and reset).
// Check a single arbitrary transition, with all state and inputs unconstrained.
// Age counts previous rising samples. Only falling samples strictly inside
// the issue-to-decision window matter.
module obligation #(parameter integer LAST=865)(
    input wire clk, reset_n, issue, current_veto,
    input wire [6:0] rights, first_rights_q,
    input wire [9:0] age_q,
    input wire killed_high_q,killed_low_q,
    output wire bad
);
    wire [9:0] age_d,age_v;
    wire [6:0] first_rights_d,first_rights_v;
    wire killed_high_d,killed_low_d,killed_high_v,killed_low_v;
    wire age_c,age_r,first_rights_c,first_rights_r,killed_high_c,killed_high_r,killed_low_c,killed_low_r;
    wire clear_to_sample,first,open,invalid;
    last_call dut(.*);
    wire reset_ok = ({age_r,first_rights_r,killed_high_r,killed_low_r}=={4{!reset_n}}) &&
        {age_v,first_rights_v,killed_high_v,killed_low_v}==0;
    wire clocks_ok = {age_c,first_rights_c,killed_high_c,killed_low_c}=={clk,clk,clk,~clk};

    // Alternative statement in terms of surviving an additional sample.
    wire same = (first_rights_q==rights);
    wire keep = !issue && !current_veto && same;
    wire first_good = !current_veto && issue;
    wire continuing = age_q>0 && age_q<LAST;
    wire high_survives = !killed_high_q && (age_q==0 ? first_good : (!continuing || keep));
    wire low_survives = !killed_low_q && (!continuing || keep);
    wire legal = reset_n && age_q+1==LAST && !killed_low_q && !killed_high_q && keep;
    wire steps_ok = age_d==(age_q>=LAST?age_q:age_q+1) &&
        first_rights_d==(age_q>0 ? first_rights_q : rights);
    assign bad = !(clocks_ok && reset_ok && steps_ok &&
                   high_survives==!killed_high_d && low_survives==!killed_low_d &&
                   clear_to_sample==legal);
endmodule
