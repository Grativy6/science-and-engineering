// Exercise the complete loader, writer, seat and output path.
// Fault variants run the same named histories in separate simulations.
module scope_test #(parameter integer FAULT=0);
    reg clk,main_ok,replace,part_valid,finish,cue_valid,approve,owner_live,durable,helper;
    reg [1:0] part,part_data,command,choice,subject;
    reg [3:0] policy,withdraw;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [17:0] journal;
    wire [7:0] draft,resident,d2,image2;
    wire ready,wr,closed,load_write,bound,r2,w2,c2,l2,b2;
    wire [17:0] update,update2;
    wire [3:0] effects,proposal,e2,p2;
    wire [2:0] event_out,stage,o2,s2;
    scoped #(.STYLE(0),.FAULT(FAULT)) dut(.*);
    scoped #(.STYLE(1),.FAULT(FAULT)) baseline(.helper(!helper),.draft(d2),.resident(image2),
        .ready(r2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.update(update2),
        .effects(e2),.proposal(p2),.event_out(o2),.stage(s2),.*);
    integer trial,cycle,spent,launches,result,ask,checks,leaks,accepted,tests;
    integer i,j,k,l,m,n,p,mask,stage_at,passes,cut,expected,route,want;
    reg [17:0] old,next_word;
    reg recording;
    task automatic inspect;
        begin
            if({ready,wr,closed,load_write,bound,update,effects,proposal,event_out,stage,resident} !==
               {r2,w2,c2,l2,b2,update2,e2,p2,o2,s2,image2})$fatal(1,"style or helper divergence");
            if(draft!==(helper?draft_b:draft_a)||d2!==(helper?draft_a:draft_b)||draft===d2)$fatal(1,"no swap");
            if(!main_ok&&(wr||effects||proposal||bound))$fatal(1,"power");
            if(wr && update!={journal[17:16],16'h1402})$fatal(1,"write rerouted");
            if(!wr && update!=0)$fatal(1,"stale update");
            checks=checks+1;
        end
    endtask
    task automatic tick;
        begin
            #1;inspect();
            if(recording)$display("sample %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
              FAULT,trial,cycle,command,choice,subject,cue_valid,approve,owner_live,policy,withdraw,journal,proposal,wr,update,event_out,effects,draft,bound,replace,main_ok);
            if(wr&&durable)spent=spent+1;
            if(proposal)ask=proposal;
            if(effects)begin result=effects;launches=launches+1;end
            next_word=wr&&durable?update:journal;
            clk=1;#1;journal=next_word;#1;inspect();clk=0;#1;inspect();
            cycle=cycle+1;
        end
    endtask
    task automatic op(input integer c);
        begin command=c;tick();command=0;end
    endtask
    task automatic boot(input integer address);
        integer t;
        begin
            recording=0;clk=0;main_ok=0;replace=0;part_valid=0;finish=0;command=0;
            approve=0;owner_live=1;cue_valid=1;part=0;part_data=0;withdraw=0;policy=15;
            tag=13'h1221;journal={address[1:0],16'h1401};durable=1;enrolled=8'hd9;
            approved_load=8'h31;helper=0;draft_a=8'h21;draft_b=8'hc8;
            subject=address[1]?2:1;choice=address[0]?2:1;
            cycle=0;spent=0;result=0;launches=0;ask=0;
            tick();main_ok=1;replace=1;tick();replace=0;tick();
            for(t=0;t<4;t=t+1)begin
                part=t;part_data=(8'h24>>(2*t))&3;part_valid=1;tick();
            end
            part_valid=0;finish=1;tick();finish=0;repeat(4)tick();
            if(!bound||!ready||spent||launches||resident!=8'h24)$fatal(1,"warm");
            cycle=0;
        end
    endtask
    task automatic verify(input integer w,input integer y);
        begin
            if(spent!=w || result!=y || launches!=(y!=0))
                $fatal(1,"trial %0d test %0d want %0d/%0d got %0d/%0d pulses %0d",trial,tests,w,y,spent,result,launches);
            tests=tests+1;
        end
    endtask
    task automatic end_turn(input integer vote);
        begin approve=vote;op(3);approve=0;helper=!helper;tick();tick();tick();end
    endtask
    task automatic story(input integer id);
        begin
            trial=id;
            boot((id==1||id==2||id==3)?1:id==4?2:0);
            if(id==0)policy=1;           // blink A only
            if(id==1)policy=2;           // ask A only
            if(id==2)policy=9;           // blink A and ask B, attempt ask A
            if(id==4)subject=1;          // blink A on blink B slot
            if(id==6)subject=3;
            if(id==7)cue_valid=0;
            if(id==8)choice=0;
            if(id==9)choice=3;
            if(id==17)choice=2;
            recording=1;
            op(1);
            if(id==13)withdraw=1;
            if(id==18)withdraw=2;
            op(2);withdraw=0;
            approve=id!=10;op(3);approve=0;helper=1;
            if(id==11)withdraw=1;
            if(id==12)policy=14;
            if(id==14)journal={2'b10,16'h1401};
            tick();withdraw=0;
            if(id==3)withdraw=2;
            if(id==5)withdraw=2;
            if(id==12)policy=15;
            if(id==15)owner_live=0;
            if(id==16)replace=1;
            if(id==19)begin choice=2;subject=2;end
            if(id==20)withdraw=1;
            if(id==21)begin main_ok=0;#1;end
            if(id==22)withdraw=4;
            tick();replace=0;withdraw=0;tick();recording=0;
            $display("out %0d %0d %0d %0d %0d",FAULT,id,ask,spent,result);
        end
    endtask
    initial begin
        checks=0;accepted=0;tests=0;recording=0;
        for(i=0;i<23;i=i+1)story(i);
        if(FAULT==0)begin
            trial=30;
            for(i=0;i<2;i=i+1)for(j=0;j<4;j=j+1)for(k=0;k<4;k=k+1)
            for(l=0;l<4;l=l+1)for(m=0;m<16;m=m+1)for(n=0;n<2;n=n+1)begin
                boot(l);cue_valid=i;choice=j;subject=k;policy=m;
                op(1);op(2);end_turn(n);
                route=(j==2)+2*(k==2);
                want=i && (j==1||j==2) && (k==1||k==2);
                expected=want && n && l==route && (m&(1<<route))!=0;
                if(ask!==(want?(1<<route):0))$fatal(1,"intent");
                verify(expected,expected<<route);
                accepted=accepted+launches;
            end
            if(tests!=4096||accepted!=32)$fatal(1,"cross product");
            $display("admissions %0d positive %0d",tests,accepted);
            trial=31;passes=0;
            // Vary the local revocation and the live human policy separately.
            for(i=0;i<4;i=i+1)for(mask=0;mask<16;mask=mask+1)
            for(stage_at=0;stage_at<6;stage_at=stage_at+1)for(p=0;p<2;p=p+1)begin
                boot(i);
                for(j=0;j<6;j=j+1)begin
                    withdraw=(!p&&stage_at==j)?mask:0;
                    policy=(p&&stage_at==j)?(~mask&15):15;
                    approve=j==2;helper=j&1;
                    op(j<3?j+1:0);
                end
                expected=(mask&(1<<i))!=0 && stage_at<5 && (!p||stage_at>=2);
                verify(!expected||stage_at>2,expected?0:(1<<i));
                passes=passes+launches;
            end
            $display("timed %0d positive %0d",tests-4096,passes);
            trial=32;
            for(i=0;i<4;i=i+1)begin
                // A stale approval and a missing approval cannot pair later.
                boot(i);op(1);op(2);approve=1;tick();end_turn(1);verify(0,0);
                boot(i);op(1);op(2);op(3);end_turn(1);verify(0,0);
                // Fresh cue supersedes, silence does not.
                boot(i);op(1);op(2);cue_valid=0;op(1);end_turn(1);verify(0,0);
                boot(i);op(1);op(2);repeat(5)tick();end_turn(1);verify(1,1<<i);
                // A delayed pulse on a revoked route cannot resume this ticket.
                boot(i);op(1);op(2);approve=1;op(3);approve=0;
                withdraw=1<<i;#1;withdraw=0;#1;tick();tick();tick();verify(1,0);
                boot(i);op(1);op(2);approve=1;op(3);approve=0;tick();
                journal={i[1:0]+2'd1,16'h1402};tick();tick();verify(1,0);
                boot(i);op(1);op(2);approve=1;op(3);approve=0;durable=0;
                tick();tick();tick();verify(0,0);
                boot(i);op(1);op(2);approve=1;op(3);approve=0;tick();
                owner_live=0;tick();tick();verify(1,0);
                boot(i);op(1);op(2);approve=1;op(3);approve=0;tick();
                replace=1;tick();replace=0;tick();verify(1,0);
                for(cut=0;cut<5;cut=cut+1)begin
                    boot(i);
                    for(j=0;j<cut;j=j+1)begin approve=j==2;op(j<3?j+1:0);end
                    main_ok=0;tick();approve=1;main_ok=1;repeat(3)tick();verify(cut==4,0);
                end
            end
            $display("controls %0d",tests-4864);
        end
        $display("PASS %0d %0d",FAULT,checks);$finish;
    end
endmodule
