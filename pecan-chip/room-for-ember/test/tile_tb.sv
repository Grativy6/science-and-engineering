// Black-box pin test for RTL, synthesis and the routed digital netlist.
module tile_tb;
  reg clk=0,rst_n=0,ena=0;
  reg [7:0] ui_in=0,uio_in=0;
  wire [7:0] uo_out,uio_out,uio_oe;
  tt_um_pecan_ember chip(.*);
  integer f,idx,line_number,expect_mask,expected_out,n,checks;
  initial begin
    n=0;checks=0;
    f=$fopen("stimulus.txt","r");
    if(!f)$fatal(1,"Missing test data");
    while(!$feof(f))begin
      if($fscanf(f,"%d %d %d %d %h %h %h %h",idx,line_number,ena,rst_n,ui_in,uio_in,expect_mask,expected_out)==8)begin
        #6;clk=1;#4;
        if(uio_out!==0 || uio_oe!==0)$fatal(1,"bidirectional pin driven");
        if((uo_out & expect_mask)!==(expected_out & expect_mask))
          $fatal(1,"test=%0d step=%0d ctrl=%h data=%h got=%h expected=%h mask=%h",
            idx,line_number,ui_in,uio_in,uo_out,expected_out,expect_mask);
        $display("pins %0d %0d %02h",idx,line_number,uo_out);
        if(expect_mask==255)checks=checks+1;
        #5;clk=0;#5;n=n+1;
      end
    end
    $display("PASS %0d cycles %0d full-byte checks",n,checks);
    $finish;
  end
endmodule
