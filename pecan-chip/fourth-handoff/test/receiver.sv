// No source schedule or label restrictions. Use the parallel specification
// to check the serial receiver for every 128-bit sequence.
module rx_check(input wire clk, input wire [127:0] offered, output wire bad);
    reg [5:0] k=0;
    reg [127:0] packet;
    always @(posedge clk) if(k==0) packet<=offered;
    always @(posedge clk)k<=k+1;
    wire [63:0] x=packet[127:64];
    wire [127:0] circular={x,x};
    wire [63:0] expected;
    genvar j;
    generate for(j=0;j<8;j=j+1)begin: rows
        fold_byte spec(circular[127-8*j-:64],expected[63-8*j-:8]);
    end endgenerate
    wire good=!(^x) && packet[63:0]==expected;
    wire complete,accepted;
    wire [62:0] serial;
    wire [4:0] digit_index=k-1;
    third_reader receiver(clk,k==0,k>0 && k<=32,packet[127-4*digit_index-:4],complete,accepted,serial);
    assign bad=k>0 && ((complete!=(k==33)) || (accepted!=(good && k==33)) ||
               serial!=((good && k==33)?x[63:1]:63'b0));
endmodule
