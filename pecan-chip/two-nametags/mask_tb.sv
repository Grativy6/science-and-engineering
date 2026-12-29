// Read all 32 digits twice, then check a different order after reset.
module mask_tb;
  reg clk=0,ena=1,rst_n=0;
  reg [7:0] ui_in=0,uio_in=0;
  wire [7:0] uio_out,uio_oe,uo_out;
  reg [127:0] captured,want;
  integer n,k,addr;
  tt_um_pecan_badge dut(.*);
  always #5 clk=!clk;
  initial begin
    if(!$value$plusargs("id=%h",want))$fatal;
    for(n=0;n<3;n=n+1)begin
      if(n!=1)begin
        rst_n=0;ui_in=0;repeat(3) @(negedge clk);
      end
      rst_n=1;ui_in=6;captured=0;
      for(k=0;k<32;k=k+1)begin
        addr=n==2 ? ((k*13+5)%32) : k;
        uio_in=128+addr;@(negedge clk);
        if(uio_out!==0 || uio_oe!==0 || uo_out[7:4]!==4'h5)$fatal(1,"pins");
        captured[127-4*addr-:4]=uo_out[3:0];
      end
      if(captured!==want)$fatal(1,"read %h expected %h",captured,want);
      $display("TAG %032h",captured);
    end
    $display("PASS 96 nibble samples");$finish;
  end
endmodule
