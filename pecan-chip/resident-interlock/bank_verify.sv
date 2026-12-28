// The whole_ember schedule returns to IDLE immediately after HID.
// Read both values from the bank just written. The existing lane-zero MAC
// sees the still-held factors again. The previous cell result stays live.
// The permission controller samples trip as a fault, which closes its turn.
module bank_verify(
    input wire clk,reset_n,write_pair,idle,prior,
    input wire [11:0] job,normal_row,
    input wire normal_bank,
    input wire [31:0] stored_h,stored_c,expected_h,expected_c,
    output wire [11:0] read_row,
    output wire read_bank,cell_bank,checking,trip
);
    reg due;
    always @(posedge clk)due<=reset_n && write_pair;
    assign checking=reset_n && due;
    assign read_row=checking ? job:normal_row;
    assign read_bank=checking ? !prior:normal_bank;
    assign cell_bank=checking ? !prior:prior;
    assign trip=checking && (!idle || write_pair || stored_h!=expected_h || stored_c!=expected_c);
endmodule
