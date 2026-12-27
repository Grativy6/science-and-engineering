// One fixed policy in front of one read-only tray question.
// A two-bit physical source selector comes from the trusted local handoff,
// never from the receipt. The nametags in the receipt are ordinary data.
// Inputs are synchronous. The owner opens one continuous grant window.
module next_receipt(
    input wire clk, reset_n, armed, window, policy, stop, valid,
    input wire [1:0] source_port, sender,
    input wire [2:0] destination,
    input wire [3:0] action,
    output wire request,
    output reg [1:0] step
);
    localparam LOCKED=2'd0, READY=2'd1, EMBER=2'd2, CINDER=2'd3;
    localparam [2:0] MY_ID=3'd5;
    localparam [3:0] TRAYS=4'd2;
    wire enabled=reset_n && armed && policy && !stop;
    wire addressed=valid && destination==MY_ID && action==TRAYS;
    wire ember=addressed && sender==1 && source_port==1;
    wire cinder=addressed && sender==2 && source_port==2;
    // Only a proposal. The reader still requires a separate owner confirmation.
    assign request=enabled && window && step==CINDER && cinder;
    always @(posedge clk)begin
        if(!enabled)step<=LOCKED;
        else if(!window)step<=valid?LOCKED:READY;
        else case(step)
            READY:step<=valid?LOCKED:EMBER;
            EMBER:if(valid)step<=ember?CINDER:LOCKED;
            CINDER:if(valid)step<=LOCKED;
            default:step<=LOCKED;
        endcase
    end
endmodule
