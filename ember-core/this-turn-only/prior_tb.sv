// Negative control. The earlier gate was meant to leave a grant open
// across turns. Give it one quiet frame, reboot and send a new ASK.
module prior_tb;
    reg clk=0,reset_n=0,turn=0,stop_now=0,valid=0,halted=0,trap=0,readable=1;
    reg [1:0] panel=0;
    reg [7:0] fence=0;
    reg [63:0] a=64'h1441282314201421,b=0;
    reg [8:0] piece;
    wire wr,idle,hold,active,proposal,show_card;
    wire done=wr;
    wire [1:0] destination,word_index,observed_light;
    wire [15:0] wdata,seat_word;
    wire [7:0] turn_fence;
    wire [12:0] ticket;
    integer hits=0,k;
    ask_port dut(.*);
    task step;
        begin
            #1;if(wr)a[31:16]<=wdata;clk=1;#1;
            if(show_card)hits=hits+1;clk=0;#1;
        end
    endtask
    task put(input [8:0] x);
        begin valid=1;piece=x;step();valid=0;end
    endtask
    initial begin
        step();reset_n=1;step();panel=1;step();panel=0;repeat(4)step();
        turn=1;step();turn=0;
        put(13);put(0);
        halted=1;step();halted=0;repeat(4)step();
        if(hits||seat_word!=16'h1421)$fatal(1,"quiet");
        reset_n=0;step();reset_n=1;step();
        turn=1;step();turn=0;
        put(1);put(2);put(3);put(4);put(5);put(6);put(7);put(8);put(9);put(10);put(11);put(12);put(0);
        halted=1;step();halted=0;repeat(7)step();
        if(hits!=1||seat_word!=16'h1422)$fatal(1,"control");
        $display("PASS %0d",hits);$finish;
    end
endmodule
