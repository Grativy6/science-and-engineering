// A private display without a command reference. Both endpoints count the
// SAME trusted samples since reset. Wires carry a card, its phase and an
// integrity bit as one synchronous word. No adversarial-packet protection.
// Controls: 1 folds a one-bit date into parity, 2 omits the date from parity.
// 3 illustrates a reader stamping the message on arrival instead of at source.
module stamp_tx #(parameter integer K=1,MODE=0,W=MODE==1?4:K+4)(
    input wire clk,main_ok,input wire [5:0] surface,
    output wire [W-1:0] sent
);
    reg [K-1:0] count;
    always @(posedge clk or negedge main_ok)
        if(!main_ok)count<=0;else count<=count+1'b1;
    wire [2:0] card;
    panel_encode encoder(surface,card);
    generate if(MODE==1)assign sent={~^{count[0],card},card};
    else if(MODE==2)assign sent={~^card,count,card};
    else assign sent={~^{count,card},count,card};
    endgenerate
endmodule

module stamp_rx #(parameter integer K=1,MODE=0,W=MODE==1?4:K+4)(
    input wire clk,main_ok,input wire [W-1:0] packet,
    output wire [5:0] seen,output wire sample_ok
);
    reg [K-1:0] expected;
    always @(posedge clk or negedge main_ok)
        if(!main_ok)expected<=0;else expected<=expected+1'b1;
    generate if(MODE==1)assign sample_ok=(^packet)!=expected[0];
    else if(MODE==2)assign sample_ok=(^{packet[W-1],packet[2:0]}) && packet[W-2:3]==expected;
    else if(MODE==3)assign sample_ok=^packet;
    else assign sample_ok=(^packet) && packet[W-2:3]==expected;
    endgenerate
    // Even a recognized symbol requires sample_ok. The decoded bits are
    // data only. No changing phase, tag or parity cone can clear a latch.
    panel_decode decoder(packet[2:0],seen);
endmodule
