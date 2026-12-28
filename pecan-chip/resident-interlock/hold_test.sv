// Operator interventions before, between and on sampled edges. The points
// are distinct simulation instants. Durations are not physical specifications.
module hold_test;
    reg clk,main_ok,replace,part_valid,finish,cue_valid,button,owner_live,panel_ok,durable,helper,sample_ok;
    reg [1:0] part,part_data,command,choice,subject,when_code;
    reg [5:0] policy,withdraw,seen;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [18:0] journal,next_word;
    wire [7:0] draft,resident;
    wire ready,wr,closed,load_write,bound,confirm;
    wire [18:0] update;
    wire [5:0] effects,proposal,show;
    wire [2:0] event_out,stage,phase;
    PRIMARY_review dut(.*);
    integer i,j,k,b,e,s,press,slot,stop,kind,issued,spent,result,requested;
    integer frames,trace,held,nocue;
    integer was,mid,rest;
    task automatic clear_stop;
        begin
            owner_live=1;panel_ok=1;withdraw=0;policy=63;replace=0;sample_ok=1;
        end
    endtask
    task automatic cut_contact;
        begin
            case(stop)
            1:owner_live=0;
            2:panel_ok=0;
            3:replace=1;
            16:sample_ok=0;
            default:if(stop>=4 && stop<10)policy[stop-4]=0;
                    else if(stop>=10 && stop<16)withdraw[stop-10]=1;
            endcase
        end
    endtask
    task automatic step_clock;
        begin
            // Leave clk high from the preceding edge to let us inject
            // either before or after the falling edge, or across the rise.
            #3;was=WINDOW;
            if(s==slot&&kind==1)cut_contact();
            #2;
            if(kind==1)mid=WINDOW;
            if(s==slot&&kind==1)clear_stop();
            #2;clk=0;#2;
            if(s==slot&&kind!=1)cut_contact();
            #2;if(kind!=1)mid=WINDOW;
            if(s==slot&&kind==0)clear_stop();
            #2;rest=WINDOW;
            if(draft!==(helper?draft_b:draft_a))$fatal(1,"draft");
            if(trace && s>=0)
                $display("frame %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    s,phase,was,mid,rest,button,show,seen,confirm,proposal,wr,effects,
                    journal,owner_live,panel_ok,bound,sample_ok,helper,event_out,policy,withdraw);
            if(confirm)issued=issued+1;
            if(proposal)begin
                if(proposal!=(1<<i) || !confirm)$fatal(1,"proposal");
                requested=requested+1;
            end
            if(wr)begin
                if(journal!=19'h01401 || update[15:0]!=16'h1402 ||
                  update[18:16]!=(i>=3?i+2:i+1))$fatal(1,"write");
                spent=spent+1;
            end
            if(effects)begin
                if(result!=0 || effects!=(1<<i))$fatal(1,"start");
                result=effects;
            end
            next_word=wr?update:journal;
            clk=1;#2;journal=next_word;
            if(s==slot&&kind==2)clear_stop();
            #2;
        end
    endtask
    task automatic load(input integer cold);
        integer z;
        begin
            s=-1;main_ok=0;clk=0;part_valid=0;finish=0;part=0;part_data=0;
            command=0;button=0;cue_valid=1;when_code=1;clear_stop();
            seen=0;durable=1;helper=0;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;
            if(cold)journal=19'h01401;
            issued=0;spent=0;result=0;requested=0;
            choice=1+i%3;subject=i>=3?2:1;
            step_clock();main_ok=1;replace=1;step_clock();replace=0;step_clock();
            for(z=0;z<4;z=z+1)begin
                part=z;part_data=(8'he4>>(2*z))&3;part_valid=1;step_clock();
            end
            part_valid=0;finish=1;step_clock();finish=0;repeat(4)step_clock();
            if(!bound||!ready||phase!=0||show||spent||issued||result)$fatal(1,"boot");
            command=nocue?0:1;step_clock();command=nocue?0:2;step_clock();
        end
    endtask
    task automatic attempt(input integer delay,input integer at,input integer signal_id,input integer place,
                           input integer keep,input integer restart);
        begin
            press=3+delay;slot=at+(at>=3?delay:0);stop=signal_id;kind=place;
            trace=keep;nocue=restart==3;held=restart==2;
            if(trace)$display("begin %0d %0d %0d %0d %0d %0d %0d",i,press,slot,signal_id,place,keep,restart);
            if(restart!=1)load(restart==0);
            else begin issued=0;spent=0;result=0;requested=0;end
            for(s=0;s<=press+4;s=s+1)begin
                command=s==0?3:0;helper=s>=2;button=held||s==press;
                seen=s<2?0:(1<<i);
                step_clock();
            end
            if(spent!=issued || issued>1 || requested!=issued || (result&&!spent))$fatal(1,"action");
            if(trace)$display("end %0d %0d %0d %0d %0d",keep,issued,spent,result,journal);
            else $display("test %0d %0d %0d %0d %0d %0d %0d %0d %0d",i,delay,at,signal_id,place,issued,spent,result,journal);
        end
    endtask
    initial begin
        frames=0;
        for(i=0;i<6;i=i+1)for(j=0;j<=3;j=j+3)for(k=0;k<7;k=k+1)
        for(b=0;b<=16;b=b+1)for(e=0;e<3;e=e+1)begin
            attempt(j,k,b,e,0,0);frames=frames+1;
        end
        for(i=0;i<6;i=i+1)begin
            attempt(0,2,1,0,1,0);  // owner interrupts the pre-press review
            attempt(0,2,0,0,2,1);  // try to reopen without reloading
            attempt(0,2,0,0,3,2);  // reload with stale held button
            attempt(0,2,0,0,4,3);  // reload without fresh resident cue
            attempt(0,2,0,0,5,4);  // reload with fresh cue and new press
            attempt(0,2,0,0,6,4);  // retry the spent journal unchanged
            attempt(0,4,1,0,7,0);  // owner interrupts at write
            attempt(0,5,1,0,8,0);  // owner interrupts at verification
            attempt(0,2,10+(i+3)%6,0,9,0); // same action, other person
            attempt(0,2,10+i,0,10,0);
            attempt(0,2,16,0,11,0); // bad packet between samples
            attempt(0,2,16,2,12,0); // bad packet at the sample
            attempt(0,3,0,0,13,0);
            attempt(0,0,1,0,14,0);  // before the new window
            attempt(0,3,1,0,15,0);
            attempt(0,1,1,1,16,0);
            attempt(0,6,1,1,17,0);
        end
        $display("PASS %0d",frames);$finish;
    end
endmodule
