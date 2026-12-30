module run;
  reg [2:0] wanted;
  reg [5:0] present, light;
  wire [5:0] possible;
  wire complete, conflict, different, unique_match, pending, invalid;
  receipt dut(.*);
  integer j,k,m;
  initial begin
    for(j=0;j<8;j=j+1) for(k=0;k<64;k=k+1) for(m=0;m<64;m=m+1) begin
      wanted=j;present=k;light=m;#1;
      $display("%0d %0d %0d %0d %b%b%b%b%b%b",j,k,m,possible,complete,conflict,different,unique_match,pending,invalid);
    end
  end
endmodule
