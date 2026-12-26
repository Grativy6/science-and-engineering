// Companion for handoff.sv. Include durable_tag.sv for receipt_step.
// A stable, ordered offer drives the storage adapter. A matching nonblank
// readback can be acknowledged without another write. The adapter must
// finish or abort its current address before it accepts another command.
module receipt_inbox #(
    parameter [3:0] EXPECTED = 4'd9
)(
    input wire rx_n, offered,
    input wire [5:0] frame,
    input wire [2:0] image,
    output wire [2:0] mask, target,
    output wire ack,
    output wire [5:0] reply
);
    wire [1:0] record;
    wire [2:0] changed;
    receipt_step core(image,frame[1:0],record,changed,target);
    wire addressed = rx_n && offered && frame[5:2]==EXPECTED;
    wire next_turn = image[2] ? record[1]!=frame[1] : frame[1];
    assign mask = addressed && next_turn ? changed : 3'b000;
    assign ack = addressed && image[2] && record==frame[1:0];
    assign reply = {EXPECTED,record};
endmodule
