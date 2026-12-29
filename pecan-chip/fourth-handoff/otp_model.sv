// BEHAVIORAL FACTORY MODEL ONLY. These are not synthesizable storage cells.
// A validated OTP IP block must replace this model for fabrication.
// The ordinary chip sees only the address and read data.
module otp144(input wire a0,a1,a2,a3,a4,a5,a6,a7,output wire q);
    reg [143:0] links;
    initial links=0;
    wire [7:0] addr={a7,a6,a5,a4,a3,a2,a1,a0};
    wire locked=&links[143:136];
    assign q=addr<144 ? links[addr] : 1'b0;
    // Test-only calls stand in for a separate wafer provisioning interface.
    // One accepted pulse changes at most one previously blank cell.
    task factory_set(input integer i);
        if(!locked && i>=0 && i<144)links[i]=1'b1;
    endtask
endmodule
