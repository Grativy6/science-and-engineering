module paired;
    reg clk=0,tx_n=1,rx_n=1, pass=1;
    reg [7:0] A=0,B=255,S=255;
    reg [2:0] inbox=0;
    reg fv=0,sv=0,ft=0,st=0,miss=0;
    reg [21:0] first=0;
    reg [22:0] second=0;
    wire wr,stable,waiting,attempt,offer,hold,accept_i,accept_j,ack;
    wire [1:0] address;
    wire [2:0] last,mask,target;
    wire [4:0] slot;
    wire [5:0] frame,reply;
    wire [7:0] data;
    integer writes=0,received=0,guard;
    handoff source(clk,tx_n,A,B,S,wr,address,data,1'b1,fv,first,ft,sv,second,st,miss,
                   accept_i,accept_j,stable,waiting,attempt,slot,last,offer,frame,
                   ack && pass,reply,hold);
    receipt_inbox sink(rx_n,offer,frame,inbox,mask,target,ack,reply);

    task tick;
        reg [2:0] thenext;
        begin
            #1;
            if(hold) $fatal(1,"unexpected fault");
            thenext=(inbox&~mask)|(target&mask);
            if(thenext[2] && thenext!=inbox) received=received+1;
            if(wr) writes=writes+1;
            clk=1;
            if(wr) case(address)
                0:A<=data;
                1:B<=data;
                2:S<=data;
                default:$fatal(1,"address");
            endcase
            inbox<=thenext;
            #1;clk=0;#1;
        end
    endtask
    task lose_power;
        begin
            tx_n=0;rx_n=0;fv=0;sv=0;first=0;second=0;
            tick();tx_n=1;rx_n=1;tick();
        end
    endtask
    task wait_ready;
        begin
            guard=0;
            while((!stable||offer)&&guard<45)begin tick();guard=guard+1;end
            if(guard>=45)$fatal(1,"no stable handoff");
        end
    endtask
    task begin_attempt;
        begin
            first=1153926;ft=!attempt;fv=1;#1;
            if(!accept_i)$fatal(1,"first");
            tick();fv=0;first=0;wait_ready();
            if(!waiting||slot!=2)$fatal(1,"lost first");
        end
    endtask
    task send_second(input integer j,input integer gap);
        begin
            second=j;st=attempt;sv=1;miss=gap;#1;
            if(!accept_j)$fatal(1,"second");
            tick();sv=0;second=0;miss=0;
        end
    endtask

    initial begin
        lose_power();begin_attempt();lose_power();
        if(!stable || !waiting || attempt!=1 || slot!=2)$fatal(1,"restore wait");
        // Same physical J is presented again by the independent fixture.
        send_second(5432410,0);
        while(!wr)tick();tick(); // payload written, selector still old
        lose_power();if(!waiting||slot!=2)$fatal(1,"abandoned partial");
        send_second(5432410,0);pass=0;
        repeat(32)tick();
        if(!offer||frame!==6'b100111||received!=1||!ack)$fatal(1,"first acceptance");
        lose_power();pass=1;wait_ready();
        if(received!=1||waiting)$fatal(1,"double delivery");
        begin_attempt();lose_power();send_second(0,1);wait_ready();
        if(received!=1 || waiting || last!=4)$fatal(1,"missed input became data");
        begin_attempt();
        st=!attempt;sv=1;second=5432410;#1;
        if(accept_j)$fatal(1,"stale sample");
        tick();sv=0;
        send_second(5432409,0);
        while(!offer)tick();
        // Whole source checkpoint survives before the receiver sees it.
        lose_power();wait_ready();
        if(received!=2 || inbox!=3'b100 || last!=1 || waiting)$fatal(1,"second acceptance");
        if(writes!=13)$fatal(1,"unexpected program count");
        $display("PASS paired link: 3 attempts, 1 cancelled, 1 partial retry, 13 sender writes, 2 receiver acceptances, 0 duplicate acceptances");
        $finish;
    end
endmodule
