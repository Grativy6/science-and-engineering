module corners(input clk,input quad,output q);
wire neg,nq,d0,d1,d2,d3;
INV_X1 neg0(.A(clk), .ZN(neg));
INV_X1 neg1(.A(quad), .ZN(nq));
DFF_X1 ii(.CK(clk), .D(d3), .Q(d0));
DFF_X1 qq(.CK(quad), .D(d0), .Q(d1));
DFF_X1 ib(.CK(neg), .D(d1), .Q(d2));
DFF_X1 qb(.CK(nq), .D(d2), .Q(d3));
BUF_X1 ob(.A(d3), .Z(q));
endmodule
