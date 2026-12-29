// All 128-bit constants and all addresses. Check preservation at every other command.
module digits(
    input wire [127:0] serial,
    input wire [7:0] ui, uio, original,
    input wire en, reset_n, output wire bad
);
    // A signal replaces the mask constant in this proof-only version.
    wire [7:0] observed;
    any_mask dut(serial,ui,uio,original,en,reset_n,observed);
    wire [31:0] wrong;
    genvar i;
    generate for(i=0;i<32;i=i+1)begin: fields
        assign wrong[i]=(uio==128+i) && (observed[6:0]!={3'b101,serial[127-i*4-:4]});
    end endgenerate
    wire select_digit=reset_n && en && ui[2:0]==3'd6 && uio>=128 && uio<160;
    assign bad=(original[7]!=observed[7]) ||
          (select_digit ? |wrong : original!=observed);
endmodule
