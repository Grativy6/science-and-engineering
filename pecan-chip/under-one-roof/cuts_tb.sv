module cuts_tb #(parameter ATOMIC=1);
    reg clk=0,reset_n=1,paused=0,done=1;
    reg [9:0] offers;
    reg [1:0] op;
    reg [3:0] target;
    reg [15:0] a,b,word_q;
    reg [7:0] selector;
    wire wr,idle,hold,pause_ack;
    wire [2:0] addr;
    wire [15:0] wdata,current;
    wire [9:0] start;
    wire [1:0] lamps;
    integer fd,n,x,p,o,t,y,k,i,bank,cut,raw,hits,cases,phases,limit,stops,rows;
    house_owner #(.ATOMIC(ATOMIC)) dut(.*);
    task tick;
        begin
            #1;
            if(wr && done)case(addr)
                0:a[7:0]<=wdata[7:0];1:a[15:8]<=wdata[7:0];
                2:b[7:0]<=wdata[7:0];3:b[15:8]<=wdata[7:0];
                4:selector<=wdata[7:0];5:word_q<=wdata;
                default:$fatal(1,"write port");
            endcase
            clk=1;#1;
            if(start!==0)begin
                if(hits||!reset_n||paused||start!==k[9:0]||current!==y[15:0]||
                    lamps!==((k & 32'd682)!=0 ? 2'b10 : 2'b01))$fatal(1,"bad start");
                hits=hits+1;
            end
            clk=0;#1;
        end
    endtask
    task quiet;
        begin op=0;target=15;offers=0;done=1;end
    endtask
    task reset_check(input integer expected);
        begin
            quiet();reset_n=0;#1;
            if(start!==0||wr||idle||lamps!==0)$fatal(1,"power");
            tick();reset_n=1;tick();
            if(!idle||hold||current!==expected[15:0])$fatal(1,"recovery %d vs %d",current,expected);
        end
    endtask
    task launch;
        begin
            paused=0;hits=0;word_q=x;a=bank?65535:x;b=bank?x:65535;selector=bank?0:255;
            reset_check(x);op=o;offers=p;target=t;tick();quiet();
            if(!wr || addr!==(ATOMIC ? 5 : bank ? 0:2))$fatal(1,"first program");
        end
    endtask
    task interrupted;
        integer wanted;
        begin
            launch();wanted=x;
            if(ATOMIC)begin
                word_q=raw?y:x;wanted=word_q;
            end else begin
                if(cut==1)tick();
                if(cut==2)repeat(3)tick();
                if(!wr || addr!==(cut==2 ? 4 : (bank ? 0:2)+cut))$fatal(1,"cut alignment");
                case(addr)
                    0:a[7:0]=raw;1:a[15:8]=raw;2:b[7:0]=raw;3:b[15:8]=raw;
                    4:begin selector=raw;if((raw==0)!=bank)wanted=y;end
                endcase
            end
            reset_check(wanted);
            if(hits)$fatal(1,"phantom start");
            if(o==0)begin
                // Retry the same caller twice with a reboot between attempts.
                offers=p;repeat(10)tick();reset_check(y);
                offers=p;repeat(10)tick();quiet();
                if(current!==y[15:0] || hits!=(wanted==x))$fatal(1,"duplicate or missed retry");
            end
            cases=cases+1;
        end
    endtask
    initial begin
        #1; // establish high before the first active-low reset, without a clock
        cases=0;phases=0;stops=0;rows=0;limit=ATOMIC?3:6;
        fd=$fopen("cuts.txt","r");if(!fd)$fatal(1,"file");
        while(!$feof(fd))begin
            n=$fscanf(fd,"%d%d%d%d%d%d\n",x,p,o,t,y,k);
            if(n!=6)$fatal(1,"vector");rows=rows+1;
            for(bank=0;bank<(ATOMIC?1:2);bank=bank+1)begin
                for(cut=0;cut<(ATOMIC?1:3);cut=cut+1)
                    for(raw=0;raw<(ATOMIC?2:256);raw=raw+1)interrupted();
                for(i=0;i<=limit;i=i+1)begin
                    launch();repeat(i)tick();
                    reset_check(i<(ATOMIC?1:4)?x:y);
                    if(hits!=((k!=0)&&(i==limit)))$fatal(1,"edge order");
                    phases=phases+1;
                end
                if(k)for(i=0;i<limit;i=i+1)begin
                    launch();repeat(i)tick();paused=1;repeat(10)tick();
                    if(hits||!pause_ack||current!=y)$fatal(1,"pause");
                    stops=stops+1;
                end
                // Change offers and panel lines while the first program stalls.
                launch();offers=1023;op=3;done=0;repeat(3)tick();
                if(!wr||hits)$fatal(1,"stall");
                quiet();repeat(10)tick();
                if(!idle || current!=y || hits!=(k!=0))$fatal(1,"latched decision");
                launch();tick();if(!ATOMIC)tick();
                if(ATOMIC)word_q=65535;else if(bank)a=65535;else b=65535;
                tick();if(!hold||hits||wr)$fatal(1,"missing readback fault");
            end
        end
        if(rows!=31 || cases!=(ATOMIC?62:47616))$fatal(1,"coverage");
        $display("PASS ATOMIC=%0d write cuts=%0d phase cuts=%0d pauses=%0d",ATOMIC,cases,phases,stops);
        $finish;
    end
endmodule
