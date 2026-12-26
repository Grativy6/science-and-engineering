// A long pause and an unreported end put exactly the same inputs on the
// gate. Test that ambiguity against two distinct observable boundaries.
module gap_tb;
    reg clk=0,reset_n=0,end_now=0,readable=1,done=1,valid=0,halted=0,trap=0;
    reg [1:0] command=0;
    reg [7:0] fence=0;
    reg [15:0] journal;
    wire write_nv,ready,live,credit,locked,ask,show_card;
    wire [3:0] phase;
    wire [15:0] write_data;
    wire [20:0] source_label;
    reg [20:0] rx_label;
    reg [8:0] piece;
    integer mode,k,delay,hits,i,writes;
    turn_guard dut(.*);
    task step;
        begin
            #1;if(write_nv)begin journal<=write_data;writes=writes+1;end
            clk=1;#1;
            if(show_card)hits=hits+1;
            if(locked || ^{show_card,live,credit}===1'bx)$fatal(1,"bad test");
            clk=0;#1;
        end
    endtask
    task put(input [8:0] id);
        begin valid=1;piece=id;step();valid=0;end
    endtask
    initial begin
        for(k=0;k<=16;k=k+1)for(mode=0;mode<3;mode=mode+1)begin
            // Each trial starts independently. All have G1 and the same sender.
            journal=16'h1420;hits=0;writes=0;reset_n=0;rx_label=0;piece=0;step();
            reset_n=1;step();command=2;step();command=0;repeat(4)step();
            if(!credit||journal!=16'h1422)$fatal(1,"bad setup");
            rx_label=source_label;
            delay=1<<k;
            for(i=0;i<delay;i=i+1)begin
                end_now=(mode==1 && i==0);
                reset_n=!(mode==2 && i==0);
                step();
            end
            reset_n=1;end_now=0;step();
            if(credit!==(mode==0)||hits)$fatal(1,"unexpected gap state");
            // The identical delayed full question and terminal message.
            put(1);put(2);put(3);put(4);put(5);put(6);put(7);put(8);put(9);put(10);put(11);put(12);put(0);
            halted=1;step();halted=0;repeat(7)step();
            if(hits!=(mode==0)||writes!=1||journal!=16'h1422)$fatal(1,"gap");
            $display("GAP %0d %0d %0d",delay,mode,hits);
        end
        $display("PASS gap");$finish;
    end
endmodule
