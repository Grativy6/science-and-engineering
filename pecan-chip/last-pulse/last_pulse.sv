// Two powered domains share an ideal simulation time base. The writer
// receives a three-line, one-hot event. There is no return channel.
module last_pulse #(parameter [7:0] FUSE=8'hd9)(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    input wire hold_ok,
    output wire ready,wr,output wire [15:0] wdata,output wire blink,
    output wire cs_n,sck,mosi,done,output wire [2:0] event_out
);
    pin_gate #(.FUSE(FUSE)) gate(.*);
    witness_spi recorder(.event_in(event_out),.*);
endmodule
