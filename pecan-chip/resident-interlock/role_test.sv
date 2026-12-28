// Exercise the complete loader, writer, seat and output path.
// Fault variants run the same named histories in separate simulations.
module role_test #(parameter integer FAULT=0);
    reg clk,main_ok,replace,part_valid,finish,cue_valid,approve,owner_live,durable,helper;
    reg [1:0] part,part_data,command,choice,subject,when_code;
    reg [5:0] policy,withdraw;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [18:0] journal;
    wire [7:0] draft,resident,d2,image2;
    wire ready,wr,closed,load_write,bound,r2,w2,c2,l2,b2;
    wire [18:0] update,update2;
    wire [5:0] effects,proposal,e2,p2;
    wire [2:0] event_out,stage,o2,s2;
    roles #(.STYLE(0),.FAULT(FAULT)) dut(.*);
    roles #(.STYLE(1),.FAULT(FAULT)) baseline(.helper(!helper),.draft(d2),.resident(image2),
        .ready(r2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.update(update2),
        .effects(e2),.proposal(p2),.event_out(o2),.stage(s2),.*);
    integer trial,cycle,spent,launches,result,ask,checks,leaks,accepted,tests;
    integer i,j,k,l,m,n,p,mask,stage_at,passes,cut,expected,route,want;
    reg [18:0] old,next_word;
    reg recording;
    task automatic inspect;
        begin
            if({ready,wr,closed,load_write,bound,update,effects,proposal,event_out,stage,resident} !==
               {r2,w2,c2,l2,b2,update2,e2,p2,o2,s2,image2})$fatal(1,"style or helper divergence");
            if(draft!==(helper?draft_b:draft_a)||d2!==(helper?draft_a:draft_b)||draft===d2)$fatal(1,"no swap");
            if(!main_ok&&(wr||effects||proposal||bound))$fatal(1,"power");
            if(wr && update!={journal[18:16],16'h1402})$fatal(1,"write rerouted");
            if(!wr && update!=0)$fatal(1,"stale update");
            checks=checks+1;
        end
    endtask
    task automatic tick;
        begin
            #1;inspect();
            if(recording)$display("sample %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
              FAULT,trial,cycle,command,choice,subject,when_code,cue_valid,approve,owner_live,policy,withdraw,journal,proposal,wr,update,event_out,effects,draft,bound,replace,main_ok);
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
            approve=0;owner_live=1;cue_valid=1;when_code=1;part=0;part_data=0;withdraw=0;policy=63;
            tag=13'h1221;journal={address[2:0],16'h1401};durable=1;enrolled=8'hd9;
            approved_load=8'h31;helper=0;draft_a=8'h21;draft_b=8'hc8;
            subject=address[2]?2:1;choice=address[1:0];
            cycle=0;spent=0;result=0;launches=0;ask=0;
            tick();main_ok=1;replace=1;tick();replace=0;tick();
            for(t=0;t<4;t=t+1)begin
                part=t;part_data=(8'he4>>(2*t))&3;part_valid=1;tick();
            end
            part_valid=0;finish=1;tick();finish=0;repeat(3)tick();
            if(!bound||!ready||spent||launches||resident!=8'he4)$fatal(1,"warm");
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

`include "role_sequences.svh"
