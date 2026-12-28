// The memory is atomic at one clock edge in this fixture. The two variants
// see opposite helper bytes. Only the credited write updates the journal.
module review_test #(parameter integer FAULT=0, CLOCKS=8);
    reg clk,main_ok,replace,part_valid,finish,cue_valid,button,owner_live,panel_ok,durable,helper;
    reg [1:0] part,part_data,command,choice,subject,when_code;
    reg [5:0] policy,withdraw,seen;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag; reg [18:0] journal,next_word;
    wire [7:0] draft,resident,d2,r2;
    wire ready,wr,closed,load_write,bound,confirm,ready2,wr2,closed2,l2,b2,ok2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    review #(.CLOCKS(CLOCKS),.FAULT(FAULT)) dut(.*);
    review #(.CLOCKS(CLOCKS),.STYLE(1),.FAULT(FAULT)) other(.helper(!helper),
       .draft(d2),.resident(r2),.ready(ready2),.wr(wr2),.closed(closed2),.load_write(l2),
       .bound(b2),.confirm(ok2),.update(u2),.effects(e2),.proposal(p2),.show(sh2),
       .event_out(o2),.stage(s2),.phase(f2),.*);
    integer i,j,k,n,m,t,r,trial,checks,tests,spent,pulses,issued,result,step,expected;
    integer buttons,frames,timed,correct,wrong,vetoes,visible_at_press;
    reg capture;
    function automatic [2:0] code(input integer lane);
        code=lane+1+(lane>=3);
    endfunction
    task automatic inspect;
        begin
            if({ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}!==
               {ready2,wr2,closed2,l2,b2,ok2,u2,e2,p2,sh2,o2,s2,f2,r2})
                $fatal(1,"encoding mismatch trial%0d step%0d",trial,step);
            if(draft!==(helper?draft_b:draft_a) || d2!==(helper?draft_a:draft_b))$fatal(1,"draft");
            if(!main_ok && (confirm||show||wr||effects||bound||proposal))$fatal(1,"power");
            if(wr && (update[15:0]!=16'h1402 || !update[17:16] || journal!=19'h01401))$fatal(1,"write");
            if(!wr && update!=0)$fatal(1,"stale write");
            checks=checks+1;
        end
    endtask
    task automatic tick;
        begin
            #1;inspect();
            if(capture)$display("sample %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                FAULT,trial,step,main_ok,command,choice,subject,when_code,cue_valid,button,seen,panel_ok,
                owner_live,policy,withdraw,replace,phase,show,confirm,proposal,wr,update,journal,effects,event_out,draft,durable);
            if(confirm)begin issued=issued+1;visible_at_press=seen;end
            if(effects)begin pulses=pulses+1;result=effects;end
            if(wr&&durable)spent=spent+1;
            next_word=wr&&durable?update:journal;clk=1;#1;journal=next_word;
            #1;inspect();clk=0;#1;inspect();step=step+1;
        end
    endtask
    task automatic op(input integer c);
        begin command=c;tick();command=0;end
    endtask
    task automatic start(input integer lane);
        integer piece;
        begin
            main_ok=0;clk=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;command=0;
            button=0;
            capture=0;cue_valid=1;when_code=1;policy=63;withdraw=0;seen=0;
            owner_live=1;panel_ok=1;durable=1;helper=0;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;journal=19'h01401;
            spent=0;issued=0;pulses=0;result=0;visible_at_press=0;step=0;
            choice=1+lane%3;subject=lane>=3?2:1;
            tick();main_ok=1;replace=1;tick();replace=0;tick();
            for(piece=0;piece<4;piece=piece+1)begin
                part=piece;part_data=(8'he4>>(2*piece))&3;part_valid=1;tick();
            end
            part_valid=0;finish=1;tick();finish=0;repeat(4)tick();
            if(!bound||!ready||phase!=0||show||spent||issued||pulses)$fatal(1,"boot");
            op(1);op(2);step=0;
        end
    endtask
    task automatic check(input integer issued_n,input integer written,input integer effect);
        begin
            if(issued!=issued_n || spent!=written || result!=effect || pulses!=(effect!=0))
                $fatal(1,"fault %0d trial %0d test %0d got %0d/%0d/%0d want %0d/%0d/%0d",
                      FAULT,trial,tests,issued,spent,result,issued_n,written,effect);
            if(effect && visible_at_press!=effect)$fatal(1,"approved another visible pair");
            tests=tests+1;
        end
    endtask
    task automatic approve_once;
        begin button=1;tick();button=0;repeat(4)tick();end
    endtask
    task automatic scenario(input integer id);
        integer a;
        begin
            trial=id;start(2);capture=1;
            if(id==3)button=1;
            if(id==12)enrolled=8'hda;
            if(id==13)approved_load=8'h32;
            if(id==14)tag=13'h1223;
            op(3);
            for(a=1;a<=13;a=a+1)begin
                seen=a==1?0:4;
                if(id==2 && a>=2)seen=1;
                if(id==4)seen=4;
                if(id==5 && a>=5)seen=0;
                if(id==8 && a==5)seen=1;
                if(id==19)seen=0;
                if(id==22 && a==4)seen=8;
                if(id==23 && a==2)seen=5;
                if(id!=3)button=id==6?a==9:id==7?0:id==18?a==2:a==4;
                helper=a>=3;
                if(id==1 && a==2)begin choice=1;command=1;end
                if(id==1 && a==3)command=2;
                if(id==9 && a==6)withdraw=4;
                if(id==10 && a==6)withdraw=2;
                if(id==11 && a==6)owner_live=0;
                if(id==15 && a==4)replace=1;
                if(id==16 && a==3)panel_ok=0;
                if(id==17 && a==5)durable=0;
                if(id==20 && a==6)journal={3'd1,16'h1402};
                if(id==21 && a==2)begin choice=1;command=1;when_code=2;end
                if(id==24 && a==6)begin choice=3;command=1;end
                if(id==25 && a==3)main_ok=0;
                if(id==26 && a==3)policy=59;
                if(id==27 && a==3)tag=13'h1223;
                if(id==28 && a==3)command=3;
                if(id==29 && a==3)begin choice=3;command=1;end
                tick();withdraw=0;command=0;when_code=1;replace=0;panel_ok=1;policy=63;tag=13'h1221;
            end
            capture=0;
            $display("case %0d %0d %0d %0d %0d %0d",FAULT,id,issued,spent,result,visible_at_press);
        end
    endtask
    initial begin
        checks=0;tests=0;capture=0;
        for(i=0;i<30;i=i+1)scenario(i);
        if(!FAULT)begin
            trial=40;correct=0;wrong=0;
            // Every six-bit rendered word, including blank and several LEDs.
            for(i=0;i<6;i=i+1)for(j=0;j<64;j=j+1)begin
                start(i);op(3);tick();seen=j;tick();approve_once();
                expected=j==(1<<i);check(expected,expected,expected<<i);
                correct=correct+(result!=0);wrong=wrong+(!result);
            end
            $display("labels %0d %0d",correct,wrong);
            trial=41;buttons=0;
            // Vary previous receipt clearance, render latency and press
            // independently. Even one held high before a fresh preview kills.
            for(i=0;i<6;i=i+1)for(j=1;j<=3;j=j+1)for(k=j+1;k<=6;k=k+1)
            for(m=0;m<=10;m=m+1)begin
                start(i);button=m==0;op(3);
                for(t=1;t<=13;t=t+1)begin
                    seen=t<j?(1<<i):t<k?0:(1<<i);button=t==m;tick();
                end
                expected=m>k&&m<=CLOCKS;
                check(expected,expected,expected<<i);buttons=buttons+expected;
            end
            $display("schedules %0d successes %0d",tests-384,buttons);
            trial=42;vetoes=0;
            // Release aperture 0 offer, 1 blank, 2 sample, 3 confirm,
            // 4 retirement, 5 decision, 6 actual registered pulse.
            for(i=0;i<6;i=i+1)for(j=0;j<6;j=j+1)for(k=0;k<7;k=k+1)
            for(m=0;m<2;m=m+1)begin
                start(i);
                for(t=0;t<=7;t=t+1)begin
                    seen=t>=2?1<<i:0;button=t==3;command=t==0?3:0;
                    withdraw=t==k&&!m?1<<j:0;policy=t==k&&m?63^(1<<j):63;tick();
                end
                expected=i!=j||k>5;
                check(i!=j||k>3,i!=j||k>3,expected<<i);
                vetoes=vetoes+(!expected);
            end
            $display("interventions 504 denials %0d",vetoes);
            trial=43;
            for(i=0;i<6;i=i+1)for(j=0;j<6;j=j+1)for(k=1;k<6;k=k+1)begin
                start(i);op(3);
                for(t=1;t<=7;t=t+1)begin
                    seen=t>=2?1<<i:0;button=t==3;command=0;
                    if(t==k)begin choice=1+j%3;subject=j>=3?2:1;command=1;end
                    tick();
                end
                check(k>3,k>3,0);
            end
            $display("overwrites 180");
            trial=44;
            for(i=0;i<6;i=i+1)for(k=0;k<=5;k=k+1)for(m=0;m<2;m=m+1)begin
                start(i);
                for(t=0;t<=7;t=t+1)begin
                    seen=t>=2?1<<i:0;button=t==3;command=t==0?3:0;
                    if(t==k)begin
                        if(m)replace=1;else main_ok=0;
                    end
                    tick();replace=0;
                end
                check(k>3,m?(k>3):(k>4),0);
            end
            $display("cuts_and_swaps 72");
        end
        $display("PASS %0d %0d %0d",FAULT,tests,checks);$finish;
    end
endmodule
