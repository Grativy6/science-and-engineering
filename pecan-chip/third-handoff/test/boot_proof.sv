// Formal probe: a stable folded row is supplied at the macro boundary.
// The added formal input is confined to a temporary verification copy.
module otp144(input wire a0,a1,a2,a3,a4,a5,a6,a7,
              input wire [62:0] factory,output wire q);
    wire [7:0] index={a7,a6,a5,a4,a3,a2,a1,a0};
    wire [63:0] x={factory,^factory};
    wire [127:0] tag={x,~x};
    // All folded rows have 64 zeroes; bits 128..135 are LSB first.
    assign q=index<128 ? tag[127-index] : index==134 || index>=136;
endmodule

module boot_check(input wire clk, input wire [62:0] value, output wire bad);
    reg [7:0] k=0;
    reg [62:0] serial;
    always @(posedge clk)begin
        k<=k+1;
        if(k==0)serial<=value;
    end
    wire [63:0] x={serial,^serial};
    wire [127:0] stream;
    wire [127:0] paired={x,x};
    assign stream[127:64]=x;
    genvar i;
    generate for(i=0;i<8;i=i+1)begin: slots
        fold_byte spec(paired[127-8*i-:64],stream[63-8*i-:8]);
    end endgenerate
    wire [7:0] seen,oe,data;
    tt_um_pecan_wafer chip(.clk(clk),.ena(1'b1),.rst_n(1'b0),.id_probe(serial),
         .ui_in(k==0?8'h00:8'h80),.uio_in(8'b0),.uo_out(seen),.uio_oe(oe),.uio_out(data));
    wire valid=k>=145 && k<=176;
    wire [4:0] digit=k-145;
    wire [7:0] goal={2'b00,k==177,valid,(valid ? stream[127-4*digit-:4] : 4'h0)};
    assign bad=k!=0 && (seen!=goal || oe!=0 || data!=0);
endmodule
