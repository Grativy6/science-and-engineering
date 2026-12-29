// Replace the last switch inside the trusted receiver. A and B are
// separate digital copies. The two masks ARE the local lane enables,
// never an upstream command, a speaker's self-report or a delayed copy.
// Bit 4 is the high data bit. Idle and ready also take a whole route.
module five_join(
    input wire [7:0] port_a, port_b,
    input wire [4:0] enable_a, enable_b,
    output reg [7:0] checked_byte
);
    // 7f is internal only. It is illegal at every step of every_reader.
    // Positive selection of one complete port blocks hybrids by construction.
    always @* begin
        case ({enable_b,enable_a})
            10'b00000_11111: checked_byte=port_a;
            10'b11111_00000: checked_byte=port_b;
            default:         checked_byte=8'h7f;
        endcase
    end
endmodule

// Keep the reader, recurrence, timing and final refusal logic unchanged.
module all_five(
    input wire clk, run,
    input wire [7:0] port_a, port_b,
    input wire [4:0] enable_a, enable_b,
    output wire done, accept,
    output wire [62:0] serial
);
    wire [7:0] checked_byte;
    five_join boundary(port_a,port_b,enable_a,enable_b,checked_byte);
    every_reader desk(clk,run,checked_byte,done,accept,serial);
endmodule
