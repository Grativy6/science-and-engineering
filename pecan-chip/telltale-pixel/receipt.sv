// Diagnostic only. One stable, simultaneous observation of a six-card set.
// Bit order is listed in design.md. A missing sample has no implied value.
module receipt(
  input wire [2:0] wanted, input wire [5:0] present, light,
  output wire [5:0] possible,
  output wire complete, conflict, different, unique_match, pending, invalid
);
  genvar i;
  generate for(i=0;i<6;i=i+1) begin: candidate
    localparam bit tail=(i>=4);
    localparam bit other=(i>=2);
    localparam bit second=(i%2!=0);
    localparam [5:0] expected={second,!second,tail,!tail,other,other};
    assign possible[i]=(((expected^light)&present)==0);
  end endgenerate
  wire [5:0] target=6'b000001 << wanted;
  assign invalid=(wanted>=6);
  assign complete=&present;
  assign conflict=(possible==0);
  assign different=!invalid && !conflict && !(|(possible & target));
  assign unique_match=!invalid && (possible==target);
  assign pending=!invalid && !unique_match && !different && !conflict;
endmodule
