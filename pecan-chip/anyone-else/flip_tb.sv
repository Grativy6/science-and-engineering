// Independent exercise of the streaming desk with one source and a
// controlled change to its word. No drive to a PECAN chip.
module flip_tb;
  reg clk=0,clear=0,sample=0,l_present=1,r_present=0;
  reg [3:0] left,right=0;
  wire [3:0] heard;
  wire done,ordinary,balanced,legal,different,changed,same_fixed,same_complete;
  desk d(.*);
  integer i,j,k,count,swaps;
  reg [127:0] fresh,x;
  task tick;
    begin #10;clk=1;#10;clk=0;end
  endtask
  task report;
    begin
      clear=1;sample=0;left=0;tick;clear=0;sample=1;
      for(k=0;k<32;k=k+1)begin
        left=x[127-4*k-:4];tick;
        if(done!==(k==31))$fatal(1,"length");
      end
      if(same_complete!==1 || different!==0 || changed!==0)$fatal(1,"single port");
    end
  endtask
  initial begin
    if(!$value$plusargs("tag=%h",fresh)) $fatal(1,"pass +tag= with the full serial");
    count=0;swaps=0;x=fresh;report;
    if({balanced,legal}!==3)$fatal(1,"unaccepted original");
    for(i=0;i<128;i=i+1)begin
      x=fresh^(128'b1<<i);report;
      if({balanced,legal}!==0)$fatal(1,"single %d",i);
      for(j=i+1;j<128;j=j+1)begin
        x=fresh^(128'b1<<i)^(128'b1<<j);
        report;
        if(legal!==0 || balanced!==(fresh[i]^fresh[j]))$fatal(1,"pair %d %d",i,j);
        count=count+1;
        if(balanced) swaps=swaps+1;
        $display("FLIP %0d %0d %b%b",i,j,balanced,legal);
      end
    end
    x=fresh^15;report;
    if(legal!==1)$fatal(1,"four-flip witness missing");
    $display("PASS 128 single, %0d double, %0d balanced, four-bit change accepted",count,swaps);
    $finish;
  end
endmodule
