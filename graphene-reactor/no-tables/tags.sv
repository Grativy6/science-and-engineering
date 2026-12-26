module tag_fixture;
    reg clk=0, rst=1, session=1, fv=0, sv=0;
    reg [21:0] first;
    reg [22:0] second;
    wire f0,s0,v0,f1,s1,v1,fc,sc,vc;
    wire [2:0] a,b,clone;
    tagged_ticks #(.SOURCE(0)) lane0(clk,rst,session,fv,first,sv,second,f0,s0,v0,a);
    tagged_ticks #(.SOURCE(1)) lane1(clk,rst,session,fv,first,sv,second,f1,s1,v1,b);
    tagged_ticks #(.SOURCE(0)) same_id(clk,rst,session,fv,first,sv,second,fc,sc,vc,clone);

    reg prev;
    integer n, step;
    reg [2:0] saved;
    task tick;
        begin #2;clk=1;#1;clk=0;#1;end
    endtask
    task send(input integer middle);
        begin
            // The pair is one of the explicit feasible witness records.
            first=middle?1153925:1153926;second=5432409;
            fv=1;sv=0;#1;
            if (!f0 || v0) $fatal(1,"idle");
            tick();
            fv=0;
            repeat(n%4) begin
                if (v0 || lane0.previous!==prev) $fatal(1,"phase changed during wait");
                tick();
            end
            sv=1;#1;
            if ({v0,v1,vc}!==3'b111 || a!=={1'b0,!prev,middle[0]} ||
                b!=={1'b1,!prev,middle[0]} || clone!==a) $fatal(1,"wrong receipt %0d",n);
            saved=a;
            tick();
            sv=0;prev=!prev;n=n+1;
            if (lane0.previous!==prev || v0) $fatal(1,"advance count");
        end
    endtask
    initial begin
        n=0;prev=0;
        #1;session=0;tick();session=1;#1;
        send(1);if(saved!==3'b011) $fatal(1,"first");
        send(1);if(saved!==3'b001) $fatal(1,"repeat");
        send(1);if(saved!==3'b011) $fatal(1,"intentional wrap");
        // Cancel a partial transaction while the phase is one.
        first=1153926;fv=1;tick();fv=0;rst=0;sv=1;#1;
        if (v0 || lane0.previous!==1) $fatal(1,"aborted sample");
        tick();sv=0;rst=1;#1;
        send(1);if(saved!==3'b001) $fatal(1,"detector reboot");
        send(1);session=0;tick();session=1;prev=0;#1;
        send(1);if(saved!==3'b011) $fatal(1,"start new session");
        for (step=0;step<32;step=step+1) send((step*7+step/3)%2);
        $display("PASS %0d frames on three instances: repeat, wrap, waits, cancel, detector reset, session alias, sibling IDs, identical-ID alias",n);
        $finish;
    end
endmodule
