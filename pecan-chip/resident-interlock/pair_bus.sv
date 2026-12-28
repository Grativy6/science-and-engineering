// Borrow the unused half of an existing read pair. During DOT, the
// hidden address wins. During FC, both values use the prior cell address.
// The existing IDLE verifier already aligns both ports. The main array
// write stays independent and receives its original address on HID.
module pair_bus(
    input wire h_use,c_use,checking,writing,normal_hbank,normal_cbank,
    input wire [11:0] normal_hrow,normal_crow,
    output wire h_bank,c_bank,watch,conflict,
    output wire [11:0] h_row,c_row,
    output wire [12:0] check_address
);
    assign h_row=c_use ? normal_crow:normal_hrow;
    assign c_row=h_use ? normal_hrow:normal_crow;
    assign h_bank=c_use ? normal_cbank:normal_hbank;
    assign c_bank=h_use ? normal_hbank:normal_cbank;
    assign watch=h_use || c_use || checking;
    assign check_address=(h_bank?13'd2492:0)+h_row;
    assign conflict=watch && (writing || (h_use && c_use) ||
        (checking && (h_use || c_use)) || h_row!=c_row || h_bank!=c_bank || h_row>=2492);
endmodule

// Price the data path without conflating combinational logic with RAM.
// A one-bit implementation never needs a second check bit.
module pair_check #(parameter integer SPLIT=0,W=SPLIT?2:1)(
    input wire [31:0] h,c,h_in,c_in,
    input wire [W-1:0] check_in,
    input wire watch,conflict,
    output wire [W-1:0] check_out,
    output wire fault
);
    wire [W-1:0] observed;
    generate if(SPLIT)begin
        assign check_out={^c_in,^h_in};
        assign observed={^c,^h};
    end else begin
        assign check_out=^{c_in,h_in};
        assign observed=^{c,h};
    end endgenerate
    assign fault=conflict || (watch && check_in!=observed);
endmodule

module pair_store #(parameter integer SPLIT=0,W=SPLIT?2:1)(
    input wire clk,writing,
    input wire [12:0] write_address,check_address,
    input wire [31:0] h,c,h_in,c_in,input wire watch,conflict,
    output wire fault
);
    // Stale checks are not reset. As with the data, valid schedules
    // overwrite an entry before using it in a new session.
    reg [W-1:0] marks[0:4983] /*verilator public_flat_rw*/;
    wire [W-1:0] check_in=marks[watch && check_address<4984?check_address:0];
    wire [W-1:0] check_out;
    pair_check #(.SPLIT(SPLIT)) check(.*);
    always @(posedge clk)if(writing)marks[write_address]<=check_out;
endmodule
