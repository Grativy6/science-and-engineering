// Try every physical word to verify admission and the even-to-even plan.
module word_tb;
    reg clk=0,reset_n=0,end_now=0,readable=1,done=0,valid=0,halted=0,trap=0;
    reg [1:0] command=0;
    reg [7:0] fence=0;
    reg [15:0] journal;
    wire write_nv,ready,live,credit,locked,ask,show_card;
    wire [15:0] write_data;
    wire [20:0] source_label;
    wire [3:0] phase;
    reg [20:0] rx_label=0;
    reg [8:0] piece=0;
    turn_guard dut(.*);
    integer q,count=0,claims=0;
    reg expected;
    task step;
        begin #1;clk=1;#1;clk=0;#1;end
    endtask
    initial begin
        for(q=0;q<65536;q=q+1)begin
            journal=q;reset_n=0;command=0;step();
            reset_n=1;step();command=2;step();
            expected=q[15:10]==5 && q[9:5]<31 && !q[0] && q[4:0]<=28;
            if(write_nv!==expected || credit || live || show_card)$fatal(1,"admission %d",q);
            if(expected)begin
                if(write_data!=q+2 || write_data[0])$fatal(1,"plan %d",q);
                claims=claims+1;
            end
            count=count+1;
        end
        if(claims!=465)$fatal(1,"admissible words");
        $display("PASS %0d %0d",count,claims);$finish;
    end
endmodule
