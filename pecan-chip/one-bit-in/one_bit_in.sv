// Narrow, synchronous experiment. One software proposal input and one
// software report output. The other ports live inside the trusted boundary.
// The 128 read-only bits include the actual four-entry resident program.
// Read every output immediately BEFORE the rising edge in that slot.
module one_bit_in #(
    parameter [7:0] RESIDENT=8'he1, REVISION=8'h31, IMAGE=8'h24
)(
    input wire clk, rst_n,
    input wire proposal, output wire report,
    input wire owner_manifest_bit, slot_current, owner_grant, stop,
    input wire [1:0] private_cue,
    output wire review, spend
);
    localparam [127:0] MODEL_TAG={"PECAN-EMBER-1",RESIDENT,REVISION,IMAGE};
    wire [7:0] program_bits=MODEL_TAG[7:0];
    wire [1:0] operation=program_bits[{private_cue,1'b0}+:2];
    wire asks=operation==2'b01;
    reg [7:0] step;
    reg matched,pending;
    wire name_phase=!step[7];
    wire name_bit=MODEL_TAG[~step[6:0]];
    wire live=rst_n && matched && slot_current && !stop;
    // review records a previous proposal. A veto now blocks a later spend.
    assign review=rst_n && step==129 && pending;
    // Only the trusted executor samples spend on the final decision edge.
    assign spend=step==130 && pending && live && owner_grant;
    assign report=rst_n && (name_phase ? name_bit :
                           (step==129 || step==131) && pending);
    always @(posedge clk or negedge rst_n)begin
        if(!rst_n)begin
            step<=0; matched<=1; pending<=0;
        end else begin
            step<=step==131 ? 8'd128 : step+1'b1;
            if(name_phase)begin
                if(name_bit!=owner_manifest_bit)matched<=0;
                pending<=0;
            end else case(step)
                128: pending<=live && proposal && asks && !owner_grant;
                129: pending<=live && pending && owner_grant;
                130: pending<=spend;
                default: pending<=0;
            endcase
        end
    end
endmodule
