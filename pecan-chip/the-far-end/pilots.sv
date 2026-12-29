// A common scan start and clock put the two source drivers and the
// reader at the same index. No external phase pin. Hold after ready.
module pilot_phase(input wire clk,run,output wire [2:0] step);
    reg [5:0] index;
    always @(posedge clk or negedge run)
        if(!run)index<=0;
        else if(index<33)index<=index+1'b1;
    // At index 24 the step is zero. Only 25 through 31 are active.
    assign step=index[5:3]==3 ? index[2:0] : 3'b000;
endmodule

// Seven columns in time. Wire j carries the parity of (j+1) AND step.
// The other source uses the complement. No change to payload or ready.
module pilot_pattern(input wire [2:0] step,input wire side_b,output wire [4:0] tag);
    genvar j;
    generate for(j=0;j<5;j=j+1)begin: lane
        localparam [2:0] LABEL=j+1;
        assign tag[j]= (^(LABEL & step)) ^ (side_b && |step);
    end endgenerate
endmodule

// Sender adapters before the last switch. Base status remains independent.
// Use the entire pair inside the fixture to drive the actual wires.
module pilot_launch(
    input wire clk,run,input wire [7:0] port_a,port_b,
    output wire [7:0] driver_a,driver_b
);
    wire [2:0] q;
    wire [4:0] ta,tb;
    pilot_phase counter(clk,run,q);
    pilot_pattern a(q,1'b0,ta);
    pilot_pattern b(q,1'b1,tb);
    assign driver_a=port_a^{3'b0,ta};
    assign driver_b=port_b^{3'b0,tb};
endmodule

// The driver outputs feed the actual last switch. Its unmodulated mirror
// uses the same effective enables and input bytes inside the trusted area.
// All checks at the listener use the actual byte from across the gap.
module pilot_reader(
    input wire clk,run,input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b,input wire [7:0] seen,
    output wire done,accept,output wire [62:0] serial
);
    wire [2:0] q;
    wire [4:0] tag;
    wire [7:0] reference_byte,checked_byte;
    pilot_phase counter(clk,run,q);
    pilot_pattern expected(q,enable_b[0],tag);
    five_join reference(port_a,port_b,enable_a,enable_b,reference_byte);
    byte_echo compare(reference_byte,seen^{3'b0,tag},checked_byte);
    every_reader desk(clk,run,checked_byte,done,accept,serial);
endmodule
