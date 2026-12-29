// Behavioral, read-only M24128-U fixture with address pins strapped to zero.
// This peer responds only to bus edges. It cannot see the chip's counters.
module bus_tb;
  reg clk=0,ena=1,rst_n=0;
  reg [7:0] ui_in=0;
  wire [7:0] uio_in,uio_out,uio_oe,uo_out;
  reg pull_data=0,stretch=0;
  wire scl=!(stretch || (uio_oe[7] && !uio_out[7]));
  wire sda=!(pull_data || (uio_oe[6] && !uio_out[6]));
  assign uio_in={scl,sda,6'b0};
  tt_um_pecan_badge dut(.*);
  always #5 clk=!clk;
  integer n,cycles,k;
  reg [127:0] captured;
  always @(posedge clk) if(ui_in[7])begin
    if(uio_out!==0 || uio_oe[5:0]!==0 || uo_out[7:4]!==0) $fatal(1,"bus pins or drive");
    if(uo_out[1])begin
      if(!scl || uio_oe[6]) $fatal(1,"sample while low or controller driving");
      captured={captured[126:0],uo_out[0]};n=n+1;
    end
    cycles=cycles+1;
    if(cycles>850)$fatal(1,"missing event");
  end
  task start_edge;
    begin
      @(negedge sda);
      if(scl!==1 || uio_oe[6]!==1)$fatal(1,"start");
      @(negedge scl);#1;
    end
  endtask
  task command(input [7:0] want,input integer reply);
    integer i;
    reg [7:0] seen;
    begin
      for(i=7;i>=0;i=i-1)begin
        @(posedge scl);#1; seen[i]=sda;
        @(negedge scl);#1;
      end
      if(seen!==want)$fatal(1,"expected %h got %h",want,seen);
      pull_data=reply!=0;
      @(posedge scl);#1;
      if(uio_oe[6]!==0)$fatal(1,"missing release at address acknowledgment");
      @(negedge scl);#1;pull_data=0;
    end
  endtask
  task give_byte(input [7:0] data,input integer last,input integer delay_high);
    integer i;
    begin
      for(i=7;i>=0;i=i-1)begin
        pull_data=!data[i];
        if(delay_high && i==3)begin
          stretch=1;repeat(5) @(negedge clk);stretch=0;
        end else @(posedge scl);
        #1;if(!scl || uio_oe[6]!==0)$fatal(1,"contended read");
        @(negedge scl);#1;
      end
      pull_data=0;
      @(posedge scl);#1;if(sda!==(last!=0))$fatal(1,"bad master acknowledgment");
      @(negedge scl);#1;
    end
  endtask
  task run(input [127:0] uid,input integer missing,input integer delay_high);
    integer j;
    begin
      ui_in=0;pull_data=0;stretch=0;
      repeat(2) @(negedge clk);
      n=0;cycles=0;captured=0;ui_in=8'h80;
      start_edge();command(8'hb0,missing!=1);
      if(missing!=1)command(8'h00,missing!=2);
      if(missing!=1 && missing!=2)command(8'h00,missing!=3);
      if(!missing || missing==4)begin start_edge();command(8'hb1,missing!=4);end
      if(!missing)
        for(j=0;j<16;j=j+1)give_byte(uid[127-j*8-:8],j==15,delay_high && j==8);
      @(posedge scl);#1;if(sda!==0)$fatal(1,"expected Stop low phase");
      @(posedge sda);#1;
      if(!scl || uio_oe!==0 || uo_out[2]!==1 || uo_out[3]!==(missing!=0))$fatal(1,"stop status %h",uo_out);
      if(!missing && (n!=128 || captured!==uid))$fatal(1,"uid %h instead of %h (%d bits)",captured,uid,n);
      if(missing && n!=0)$fatal(1,"phantom read");
      if(!missing && !delay_high && cycles!=732)$fatal(1,"unexpected length %d",cycles);
      $display("BUS %032h %0d %0d %0d %0d",captured,missing,delay_high,n,cycles);
      @(negedge clk);ui_in=0;
    end
  endtask
  localparam [127:0] A=128'hc45a97d0d3a6b17f83cf009ce4b92776;
  initial begin
    run(A,0,0);run(A ^ (128'd1<<127),0,0);run(A,0,0);run(A,0,1);
    for(k=1;k<=4;k=k+1)run(A,k,0);
    for(k=0;k<128;k=k+1)run(A^(128'd1<<k),0,0);
    run(0,0,0);run(~128'b0,0,0);
    $display("PASS 138 bus reads");$finish;
  end
  initial begin #1500000;$fatal(1,"watchdog");end
endmodule
