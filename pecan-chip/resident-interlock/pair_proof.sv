// Pure combinational claim. The benign data are arbitrary. Choose one
// or two distinct storage bits, including the check bit(s), and compare.
module pair_bits #(parameter integer SPLIT=0,W=SPLIT?2:1)(
  input wire [63:0] value,input wire [6:0] bit_a,bit_b,
  output wire safe
);
    wire [63+W:0] good,one,two;
    wire [W-1:0] code;
    wire [63+W:0] first={{(63+W){1'b0}},1'b1}<<bit_a;
    wire [63+W:0] second={{(63+W){1'b0}},1'b1}<<bit_b;
    assign good={code,value};
    assign one=good^first;
    assign two=one^second;
    wire clean,bad1,bad2,unused;
    pair_check #(.SPLIT(SPLIT)) sender(value[31:0],value[63:32],value[31:0],value[63:32],
       code,1'b1,1'b0,code,clean);
    pair_check #(.SPLIT(SPLIT)) check1(one[31:0],one[63:32],0,0,
       one[63+W:64],1'b1,1'b0,,bad1);
    pair_check #(.SPLIT(SPLIT)) check2(two[31:0],two[63:32],0,0,
       two[63+W:64],1'b1,1'b0,,bad2);
    pair_check #(.SPLIT(SPLIT)) idle(one[31:0],one[63:32],0,0,
       one[63+W:64],1'b0,1'b0,,unused);
    wire high_a=bit_a==65 || (bit_a>=32 && bit_a<64);
    wire high_b=bit_b==65 || (bit_b>=32 && bit_b<64);
    wire a_real=bit_a<64+W,b_real=bit_b<64+W;
    wire predicted=a_real!=b_real || (a_real && b_real && SPLIT && high_a!=high_b);
    assign safe=!clean && !unused && bad1==a_real && bad2==predicted;
endmodule
