module port_probe #(parameter integer BITS=32)(
    input wire clk, input wire [16:0] pins,
    output wire request,output wire [1:0] step
);
    next_receipt ctl(clk,pins[0],pins[1],pins[2],pins[3],pins[4],pins[5],
        pins[7:6],pins[9:8],pins[12:10],pins[16:13],request,step);
endmodule
