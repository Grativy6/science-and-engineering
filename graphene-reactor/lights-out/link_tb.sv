module test_link;
    reg clk=0, tx_n=1, rx_n=1, submit=0, middle=0, pass_frame=1, pass_ack=1;
    reg [2:0] s,r;
    wire ready, offering, replying;
    wire [5:0] frame;
    wire [2:0] sm,st,rm,rt;
    durable_link dut(clk,tx_n,rx_n,submit,middle,ready,offering,frame,
                     pass_frame,pass_ack,replying,s,r,sm,st,rm,rt);
    reg [2:0] olds,oldr,ns,nr,goal;
    integer accepted,committed,idx,decision,side,keep,k,n,tests=0,faults=0,lost=0;
    integer txwrite=0,rxwrite=0;

    function automatic visible_change(input [2:0] a,input [2:0] b);
        visible_change=b[2] && (!a[2] || a[1:0]!=b[1:0]);
    endfunction
    task observe;
        begin
            if(visible_change(olds,s)) begin
                committed=committed+1;
                if(s!==goal || committed>1) $fatal(1,"bad sender transition");
            end
            if(visible_change(oldr,r)) begin
                accepted=accepted+1;
                if(r!==goal || accepted>committed) $fatal(1,"bad or duplicate acceptance");
            end
            if(ready && (committed!=accepted)) $fatal(1,"unsafe ready");
        end
    endtask
    task cycle(input integer stall);
        begin
            #1;olds=s;oldr=r;
            if((|sm) && (|rm)) $fatal(1,"two writers");
            if(offering && frame!=={4'd9,s[1]^s[0],s[1]}) $fatal(1,"wrong frame");
            if(replying && !pass_ack) lost=lost+1;
            if(pass_ack && replying && offering && (!r[2]||frame!=={4'd9,r[1]^r[0],r[1]}))
                $fatal(1,"ack for wrong durable record");
            ns=stall?s:(s&~sm)|(st&sm);
            nr=stall?r:(r&~rm)|(rt&rm);
            #1;clk=1;s<=ns;r<=nr;#1;clk=0;#1;
            observe();
        end
    endtask
    task crash(input integer which, input integer after_write);
        begin
            #1;olds=s;oldr=r;
            ns=s;nr=r;
            if(which & 1) begin
                if(|sm) txwrite=txwrite+1;
                if(after_write) ns=(s&~sm)|(st&sm);
            end
            if(which & 2) begin
                if(|rm) rxwrite=rxwrite+1;
                if(after_write) nr=(r&~rm)|(rt&rm);
            end
            if(which & 1) tx_n=0;
            if(which & 2) rx_n=0;
            s=ns;r=nr;#1;observe();
            if((!tx_n && (offering||ready||(|sm)))||(!rx_n && (replying||(|rm))))
                $fatal(1,"live during reset");
            cycle(0);tx_n=1;rx_n=1;#1;
            faults=faults+1;
        end
    endtask
    task drain;
        integer i;
        begin
            pass_frame=1;pass_ack=1;
            for(i=0;i<15;i=i+1) cycle(0);
            if(!ready || offering || replying || dut.rx!==1 || accepted!=committed)
                $fatal(1,"no recovery");
            if(s[2]!==r[2] || (s[2] && s!==r)) $fatal(1,"different endpoints");
        end
    endtask
    initial begin
        // Four blank staging configurations, four populated records, two
        // incoming verdicts, every endpoint, both survivor classes.
        for(idx=0;idx<8;idx=idx+1)for(decision=0;decision<2;decision=decision+1)
        for(side=1;side<=3;side=side+1)for(keep=0;keep<=1;keep=keep+1)
        for(k=0;k<=12;k=k+1) begin
            tx_n=0;rx_n=0;s=idx;r=idx;submit=0;committed=0;accepted=0;
            middle=decision;#2;tx_n=1;rx_n=1;#1;
            goal={1'b1,middle,(s[2]?~(s[1]^s[0]):1'b1)^middle};
            drain();submit=1;cycle(0);submit=0;
            for(n=0;n<k;n=n+1) cycle(0);
            crash(side,keep);drain();
            if(k>=4 && (committed!=1 || accepted!=1)) $fatal(1,"lost committed input");
            tests=tests+1;
        end
        // Same pulse repeatedly. Delay writes, drop offer, lose reply,
        // restart both. Every committed record should be accepted once.
        tx_n=0;rx_n=0;s=0;r=0;submit=0;#2;tx_n=1;rx_n=1;#1;
        committed=0;accepted=0;drain();
        for(idx=0;idx<12;idx=idx+1) begin
            accepted=0;committed=0;middle=(idx/3)%2;
            goal={1'b1,middle,(s[2]?~(s[1]^s[0]):1'b1)^middle};
            submit=1;cycle(0);submit=0;
            cycle(1);cycle(1);
            pass_frame=0;
            repeat(6)cycle(0);
            pass_ack=0;pass_frame=1;
            repeat(9)cycle(0);
            if(accepted!=1 || committed!=1 || ready) $fatal(1,"reply loss");
            crash(3,0);drain();
        end
        if(tests!=1248 || !lost || !txwrite || !rxwrite) $fatal(1,"coverage");
        $display("PASS %0d seeded trials, %0d resets, %0d sender and %0d receiver write cuts, %0d suppressed ACK cycles.",tests,faults,txwrite,rxwrite,lost);
        $finish;
    end
endmodule
