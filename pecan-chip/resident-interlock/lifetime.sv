// One free sampling step per rising edge. Only the first step forces reset.
// Leave both G1 readback choices and all load/control inputs symbolic.
module lifetime(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,local_input,
    input wire approve,owner_live,
    input wire [7:0] enrolled,approved_load,draft_a,draft_b,
    input wire [12:0] tag,input wire read_spent,input wire durable,helper,
    output wire violation
);
    reg booted=0;
    always @(posedge clk)booted<=1;
    wire main_ok=booted && power;
    wire [15:0] word_q=read_spent?16'h1402:16'h1401;
    wire bad,blink,bound,load_write;
    wire [7:0] resident;
    monitor dut(.*);
    // Include the initial reset step. In the positive control the only
    // bad state is a successful start, which must be reachable.
`ifdef CHECK_LIVE
    assign violation=blink;
`else
    assign violation=bad;
`endif
endmodule
