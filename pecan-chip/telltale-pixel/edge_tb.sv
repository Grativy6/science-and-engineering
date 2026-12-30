module edge_tb;
 reg clk=0,reset_n=0,begin_scan=0,stop=0,valid=0,light=0,press=0;
 reg [2:0] expected;
 wire busy,done,request_pixel,complete,reported_match;
 wire [14:0] index;
 edge_check dut(.*);
 integer n,i,t,bits,omit,veto,bad_button,got;
 task tick;begin #1;clk=1;#1;clk=0;#1;end endtask
 initial begin
    tick();reset_n=1;
    while(!$feof(32'h8000_0000))begin
      got=$fscanf(32'h8000_0000,"%d %d %d %d %d\n",t,bits,omit,veto,bad_button);
      if(got==5)begin
        expected=t;begin_scan=1;press=0;stop=0;tick();
        begin_scan=0;expected=7;
        for(i=0;i<7;i=i+1)begin
            if(!busy || done || reported_match || (request_pixel!=(i!=3)))$fatal(1);
            if(request_pixel)$write("%0d ",index);
            light=(bits>>i)&1;valid=(i!=omit);press=(i==3)^(i==bad_button);stop=(i==veto);
            tick();
        end
        if(!done || busy)$fatal(1);
        $display("%b %b",complete,reported_match);
      end
    end
 end
endmodule
