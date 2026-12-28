// Independent predicate for the fixed G1 comparison. At step 6, the
// monitored event must have had admission at 3, seal at 4, decision at 5.
module identity_check(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,input wire [12:0] tag,
    input wire [15:0] word_q,input wire durable,
    output wire bad,blink,reference
);
    wire ready,wr;
    wire [15:0] wdata;
    wire [2:0] event_out;
    pin_gate dut(.*);
    wire grant=owner_live && verified_local && !changed &&
               enrolled==8'hd9 && approved_load==live_load && tag==13'h1221;
    reg [7:0] admitted_load;
    reg valid_issue, valid_commit, expected_start;
    always @(posedge clk)begin
        if(approve)admitted_load<=live_load;
        valid_issue<=grant && approve && word_q==16'h1401;
        valid_commit<=valid_issue && grant && live_load==admitted_load &&
                      durable && word_q==16'h1401;
        expected_start<=valid_commit && grant && live_load==admitted_load &&
                        word_q==16'h1402;
    end
    assign reference=expected_start;
    assign bad=blink!=reference;
endmodule
