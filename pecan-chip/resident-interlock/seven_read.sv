// Isolated observer for one fixed D9/E4/G1 blink slot. At most one
// corrupted bit per observation. Counts identify a previous approval,
// not necessarily completion, output, or the latest attempt.
module seven_read(input wire [6:0] raw,output wire [1:0] recipient);
    function automatic [1:0] count3(input [2:0] v);
        count3={1'b0,v[0]}+{1'b0,v[1]}+{1'b0,v[2]};
    endfunction
    wire [1:0] a=count3(raw[3:1]);
    wire [1:0] b=count3(raw[6:4]);
    // A single private one with no common mark could just be a bad read
    // of an unused bank. The common mark is programmed last.
    wire a_ok=a>b && (a>=2 || raw[0]);
    wire b_ok=b>a && (b>=2 || raw[0]);
    assign recipient={b_ok,a_ok};
endmodule
