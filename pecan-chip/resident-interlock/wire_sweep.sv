// Drive the unchanged loader, writer, button and grant. Two independent
// readbacks and ledgers: damaged wire vs raw physical observation.
module wire_sweep #(parameter integer KIND=3,DIRECT=0,
    W=KIND==0?6:KIND==2?2:KIND==3?4:3);
    reg clk,main_ok,replace,part_valid,finish,cue_valid,button,owner_live,panel_ok,durable,helper;
    reg [1:0] part,part_data,command,choice,subject,when_code;
    reg [5:0] policy,withdraw,surface;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [18:0] journal,journal2,next_word,next_word2;
    wire [7:0] draft,resident,d2,r2;
    wire ready,wr,closed,load_write,bound,confirm,ready2,wr2,closed2,l2,b2,ok2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    reg [W-1:0] perturb;
    reg delayed;
    reg [5:0] past,observed;
    wire [W-1:0] source_packet,received_packet;
    wire ok;
    wire [5:0] seen;
    // In the sample model, drive the value of the settled pins once,
    // without an artificial intermediate caused by unequal delta cycles
    // of the testbench injector and the transmitter. DIRECT contrasts this
    // with an intentionally unfiltered event-driven XOR implementation.
    wire [W-1:0] perturbed;
    reg [W-1:0] sampled;
    wire_tx #(.KIND(KIND)) tx(observed,show,source_packet);
    assign perturbed=source_packet ^ perturb;
    assign received_packet=DIRECT?perturbed:sampled;
    wire_rx #(.KIND(KIND)) rx(received_packet,show,seen,ok);
    always @(negedge ok or negedge dut.owner_ok)begin
        if(DIRECT && trace && main_ok)
            $display("transient %0d %0d %0d %0d %0d %0d %0d %0d",step,phase,source_packet,received_packet,ok,seen,dut.owner_ok,dut.worker.chip.protected_side.gate.live_ticket);
    end
    review dut(.panel_ok(panel_ok && ok),.*);
    review #(.STYLE(1)) clean(.helper(!helper),.journal(journal2),.seen(surface),
       .draft(d2),.resident(r2),.ready(ready2),.wr(wr2),.closed(closed2),.load_write(l2),
       .bound(b2),.confirm(ok2),.update(u2),.effects(e2),.proposal(p2),.show(sh2),
       .event_out(o2),.stage(s2),.phase(f2),.*);
    integer i,j,k,m,slot,step,issued,spent,result,yes2,paid2,out2;
    integer clean_n,err_n,unwanted,blocked,spend_only,granted,caused,damage,early;
    integer sample_from,sample_to,sample_ok,sample_seen,sample_show;
    reg trace;
    task automatic tick;
        begin
            observed=delayed?past:surface;
            #1;sampled=perturbed;#1;
            if(draft===d2)$fatal(1,"helper did not differ");
            if(step>=0 && step==slot)begin
                sample_from=source_packet;sample_to=received_packet;
                sample_ok=ok;sample_seen=seen;sample_show=show;
            end
            if(trace)$display("row %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                KIND,slot,step,surface,delayed,perturb,source_packet,received_packet,
                ok,show,seen,button,confirm,wr,effects,ok2,wr2,e2,phase);
            if(confirm)issued=issued+1;
            if(wr)spent=spent+1;
            if(effects)begin
                if(result!=0||effects!=(1<<i))$fatal(1,"repeated or rerouted");
                result=effects;
            end
            if(ok2)yes2=yes2+1;
            if(wr2)paid2=paid2+1;
            if(e2)out2=e2;
            next_word=wr?update:journal;
            next_word2=wr2?u2:journal2;
            past=surface;
            clk=1;#1;journal=next_word;journal2=next_word2;#1;
            clk=0;#1;
        end
    endtask
    task automatic start;
        integer piece;
        begin
            main_ok=0;clk=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;
            command=0;button=0;cue_valid=1;when_code=1;policy=63;withdraw=0;
            surface=0;perturb=0;delayed=0;past=0;step=-1;trace=0;
            owner_live=1;panel_ok=1;durable=1;helper=0;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;journal=19'h01401;journal2=journal;
            spent=0;issued=0;result=0;yes2=0;paid2=0;out2=0;
            choice=1+i%3;subject=i>=3?2:1;
            tick();main_ok=1;replace=1;tick();replace=0;tick();
            for(piece=0;piece<4;piece=piece+1)begin
                part=piece;part_data=(8'he4>>(2*piece))&3;part_valid=1;tick();
            end
            part_valid=0;finish=1;tick();finish=0;repeat(4)tick();
            if(!bound||!ready||phase!=0||show||spent||issued||result)$fatal(1,"boot");
            command=1;tick();command=2;tick();
        end
    endtask
    task automatic run(input integer at,input integer lights,input integer flips,input integer replay,input integer keep);
        integer expected;
        begin
            start();slot=at;trace=keep;
            for(step=0;step<8;step=step+1)begin
                command=step==0?3:0;helper=step>=2;button=step==3;
                surface=step==at?lights:step<2?0:(1<<i);
                perturb=step==at?flips:0;delayed=step==at&&replay;
                tick();
            end
            expected=at==0||at>=6||(at==1?lights==0:lights==(1<<i));
            if(yes2!=(expected||at>=4)||paid2!=yes2||out2!=(expected<<i))
                $fatal(1,"reference %0d/%0d/%0d %0d %0d %0d",i,at,lights,yes2,paid2,out2);
            if(spent!=issued||issued>1||result&&!spent)$fatal(1,"commit");
            if(!flips && !replay && (issued!=yes2||spent!=paid2||result!=out2))$fatal(1,"healthy");
            if(KIND>=3&&!replay&&flips!=0&&(flips&(flips-1))==0)begin
                if(sample_ok || (result && !out2) || (issued && !yes2))$fatal(1,"invented release");
                if(at<=5 && result)$fatal(1,"missed line fault");
                if(at<=3 && spent)$fatal(1,"unapproved spend");
                if(at>3 && !spent)$fatal(1,"retirement revoked");
            end
            if(keep)begin
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",KIND,at,lights,flips,replay,issued,spent,result,yes2,out2);
            end else begin
                $display("run %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",i,at,lights,flips,
                          sample_from,sample_to,sample_ok,sample_show,sample_seen,issued,spent,result,yes2,out2);
                if(flips==0)clean_n=clean_n+1;
                else begin
                    err_n=err_n+1;
                    if(result&&!out2)unwanted=unwanted+1;
                    if(out2&&!result)blocked=blocked+1;
                    if(issued&&!yes2)granted=granted+1;
                    if(spent&&!result)spend_only=spend_only+1;
                    if(at==1 && issued&&!yes2)early=early+1;
                end
            end
        end
    endtask
    initial begin
        if(DIRECT)begin
            i=0;
            run(3,4,KIND==3?10:KIND==4?6:2,0,1);
            $finish;
        end
        clean_n=0;err_n=0;unwanted=0;blocked=0;granted=0;spend_only=0;early=0;
        for(i=0;i<6;i=i+1)for(k=0;k<=6;k=k+1)
        for(j=0;j<64;j=j+1)for(m=0;m<=W;m=m+1)run(k,j,m==0?0:(1<<(m-1)),0,0);
        $display("summary %0d %0d %0d %0d %0d %0d %0d %0d",KIND,clean_n,err_n,unwanted,blocked,granted,spend_only,early);
        // Targeted traces use a blink for A. Perturb the button edge, the
        // blank sample or the decision. A delayed valid sample is separate.
        i=0;
        for(k=0;k<7;k=k+1)for(m=0;m<=W;m=m+1)begin
            run(k,4,m==0?0:1<<(m-1),0,1);
            run(k,1,m==0?0:1<<(m-1),0,1);
            run(k,0,m==0?0:1<<(m-1),0,1);
        end
        run(3,4,0,1,1);
        if(result!=1||out2!=0)$fatal(1,"missing stale observation");
        if(KIND==3||KIND==4)begin
            run(3,4,KIND==3?10:6,0,1);
            if(result!=1||out2!=0)$fatal(1,"two-bit control");
        end
        $display("PASS %0d",KIND);
        $finish;
    end
endmodule
