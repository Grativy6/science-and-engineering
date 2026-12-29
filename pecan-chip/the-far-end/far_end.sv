// Two receiver options for the unchanged 33-sample protocol.
// Only the test fixture can choose which wires to replace. Both guards
// use the actual sample that is presented to the reader, with a separate
// reference from inside PECAN. 0x7f is the existing internal refusal.
module byte_echo(input wire [7:0] launched, seen, output wire [7:0] checked_byte);
    assign checked_byte = (launched == seen) ? seen : 8'h7f;
endmodule

// Five independent scalar samples. Each is an unsigned 0..31 reading
// of ONE conductor at the receiver. This block starts AFTER digitization.
// Bits 4 and 3 choose a level center 4, 12, 20 or 28. Accept +/- 2.
// Side A owns centers 4 and 12. Side B owns 20 and 28.
module level_check(
    input wire [7:0] launched, input wire selected_b,
    input wire [24:0] samples, input wire [2:0] status_seen,
    output wire [7:0] checked_byte
);
    wire [4:0] bits,good;
    genvar j;
    generate for(j=0;j<5;j=j+1)begin: lane
        wire [4:0] q=samples[5*j+:5];
        assign bits[j]=q[3];
        assign good[j]=(q[2:0]>=2 && q[2:0]<=6) && (q[4]==selected_b);
    end endgenerate
    wire [7:0] arrival={status_seen,bits};
    assign checked_byte = (&good && arrival==launched) ? arrival : 8'h7f;
endmodule

module echo_reader(
    input wire clk,run, input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b, input wire [7:0] seen,
    output wire done,accept,output wire [62:0] serial
);
    wire [7:0] launched,checked_byte;
    five_join last_switch(port_a,port_b,enable_a,enable_b,launched);
    byte_echo compare(launched,seen,checked_byte);
    every_reader desk(clk,run,checked_byte,done,accept,serial);
endmodule

module far_reader(
    input wire clk,run, input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b,
    input wire [24:0] samples, input wire [2:0] status_seen,
    output wire done,accept,output wire [62:0] serial
);
    wire [7:0] launched,checked_byte;
    five_join last_switch(port_a,port_b,enable_a,enable_b,launched);
    // Only a whole local route can yield a legal launched byte. On these
    // routes enable_b[0] is the intended local side for all five lanes.
    level_check compare(launched,enable_b[0],samples,status_seen,checked_byte);
    every_reader desk(clk,run,checked_byte,done,accept,serial);
endmodule
