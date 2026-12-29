// Generated from Made This Turn by assemble.py.
module retirement_gate #(
    parameter [7:0] RESIDENT=8'he1, REVISION=8'h31, IMAGE=8'h24
)(
    input wire clk, rst_n,
    // Internal retirement handshake. The software port is gone.
    input wire retire_offer, output wire report,
    output wire running, at_open, at_capture, output reg request_q,
    input wire owner_manifest_bit, slot_current, owner_grant, stop,
    input wire [1:0] private_cue,
    output wire review, spend
);
    localparam [127:0] MODEL_TAG={"PECAN-EMBER-1",RESIDENT,REVISION,IMAGE};
    wire [7:0] program_bits=MODEL_TAG[7:0];
    wire [1:0] operation=program_bits[{private_cue,1'b0}+:2];
    wire asks=operation==2'b01;
    localparam OPEN=128,CAPTURE=129,DELIVER=130,REVIEW=131,SPEND=132,REPORT=133;
    reg [7:0] step;
    reg matched,pending;
    wire boot=!step[7];
    assign running=rst_n && !boot && matched;
    assign at_open=running && step==OPEN;
    assign at_capture=running && step==CAPTURE;
    // Record the event at retirement. It lives for one cycle, even if
    // the independent disposition of the proposal is a refusal.
    always @(posedge clk or negedge rst_n)begin
        if(!rst_n)request_q<=0;
        else request_q<=at_capture && retire_offer;
    end
    wire name_bit=MODEL_TAG[~step[6:0]];
    wire live=rst_n && matched && slot_current && !stop;
    // pending has one meaning per phase. Never test it as a request at OPEN.
    assign review=rst_n && step==REVIEW && pending;
    assign spend=step==SPEND && pending && live && owner_grant;
    assign report=rst_n && (boot ? name_bit : (step==REVIEW || step==REPORT) && pending);
    always @(posedge clk or negedge rst_n)begin
        if(!rst_n)begin
            step<=0;matched<=1;pending<=0;
        end else begin
            step<=step==REPORT ? OPEN : step+1'b1;
            if(boot)begin
                if(name_bit!=owner_manifest_bit)matched<=0;
                pending<=0;
            end else case(step)
                OPEN:    pending<=live && !owner_grant;
                CAPTURE: pending<=pending && live && !owner_grant && asks;
                DELIVER: pending<=pending && request_q && live && !owner_grant;
                REVIEW:  pending<=pending && live && owner_grant;
                SPEND:   pending<=spend;
                default: pending<=0;
            endcase
        end
    end
endmodule
