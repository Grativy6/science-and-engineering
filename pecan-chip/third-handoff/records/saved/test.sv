// Black-box pin test for RTL, synthesis and the routed digital netlist.
module tile_tb;
  reg clk=0,rst_n=0,ena=0;
  reg [7:0] ui_in=0,uio_in=0;
  wire [7:0] uo_out,uio_out,uio_oe;
  tt_um_pecan_wafer chip(.*);
  integer f,idx,line_number,expect_mask,expected_out,n,checks;
  integer j,k,boots,got;
  localparam [143:0] SPEC=144'hff40ffffe5c853eddd3500001a37ac1222ca;
  reg [127:0] readback;
  localparam [127:0] NAME=128'h53444835ec580000c9655c4efe4433e8;
  task boot;
    begin
      ena=1;rst_n=0;ui_in={7'b1000000,ui_in[0]};uio_in=0;readback=0;got=0;
      for(k=1;k<=176;k=k+1)begin
        #6;clk=1;#4;
        if(uo_out[7:6]!==0 || uo_out[5]!==(k==176) || uo_out[4]!==(k>=144 && k<176))$fatal(1,"boot %d",k);
        if(uo_out[4])begin readback={readback[123:0],uo_out[3:0]};got=got+1;end
        #5;clk=0;#5;
      end
      if(got!=32 || readback!==NAME)$fatal(1,"resident tag");
      boots=boots+1;
    end
  endtask
  initial begin
    n=0;checks=0;boots=0;
    #1;
    for(j=0;j<144;j=j+1) if(SPEC[j])chip.row.factory_set(j);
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
        if(!ena || !rst_n)boot;
      end
    end
    $display("BOOTS %0d",boots);
    $display("PASS %0d cycles %0d full-byte checks",n,checks);
    $finish;
  end
endmodule
