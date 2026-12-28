// Encoders observe the actual six indicators at a trusted tap.
// KIND 0: six raw leads. 1: earlier literal code. 2: earlier comparator.
// 3: literal with odd parity. 4: blank / match / other in one-hot form.
// The comparator's expected card has to arrive on an independent trusted path.
module wire_tx #(parameter integer KIND=3,
    W=KIND==0?6:KIND==2?2:KIND==3?4:3)(
    input wire [5:0] surface,reference,
    output wire [W-1:0] packet
);
    generate if(KIND==0)begin: raw
        assign packet=surface;
    end else if(KIND==1 || KIND==3)begin: literal
        wire [2:0] symbol;
        panel_encode encode(surface,symbol);
        if(KIND==3)assign packet={~^symbol,symbol};
        else assign packet=symbol;
    end else if(KIND==2)begin: compact
        panel_compare compare(surface,reference,packet);
    end else begin: status
        wire lit=|surface;
        wire same=surface==reference;
        assign packet={lit && !same,lit && same,!lit};
    end endgenerate
endmodule

module wire_rx #(parameter integer KIND=3,
    W=KIND==0?6:KIND==2?2:KIND==3?4:3)(
    input wire [W-1:0] packet,input wire [5:0] reference,
    output wire [5:0] seen,output wire ok
);
    generate if(KIND==0)begin: raw
        assign seen=packet;
        assign ok=1;
    end else if(KIND==1 || KIND==3)begin: literal
        wire [5:0] decoded;
        panel_decode decode(packet[2:0],decoded);
        assign ok=(KIND==1) || (^packet);
        assign seen=ok?decoded:6'd63;
    end else if(KIND==2)begin: compact
        panel_classify decode(packet,reference,seen);
        assign ok=1;
    end else begin: status
        assign ok=packet==1 || packet==4 || (packet==2 && |reference);
        assign seen=packet==1 ? 0 : packet==2 && ok ? reference : 6'd63;
    end endgenerate
endmodule

// The perturbation port belongs only to the test fixture, never the owner.
// The two endpoints are synthesized separately for cell accounting.
module wire_fixture #(parameter integer KIND=3,
    W=KIND==0?6:KIND==2?2:KIND==3?4:3)(
    input wire [5:0] surface,reference,
    input wire [W-1:0] perturb,
    output wire [W-1:0] source_packet,received_packet,
    output wire [5:0] seen,output wire ok
);
    wire_tx #(.KIND(KIND)) tx(surface,reference,source_packet);
    assign received_packet=source_packet ^ perturb;
    wire_rx #(.KIND(KIND)) rx(received_packet,reference,seen,ok);
endmodule
