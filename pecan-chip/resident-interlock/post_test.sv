// Posedge fixture. All inputs except the falling contact pulse are stable
// before each sampled edge. The journal survives resident resets. No grants
// can be issued by the two messages or by the event itself.
module post_test #(parameter integer STYLE=0,MODE=0);
    reg clk,main_ok,replace,part_valid,finish,turn,button,owner_live,panel_ok,sample_ok;
    reg [1:0] part,part_data,recipient,work,meal,cancel_name,suggestion;
    reg [5:0] policy,withdraw;
    reg durable,helper,set_map,back,token_valid,halted,trap,splice;
    reg [8:0] token_id,helper_piece;
    reg [1:0] source,target,report,deny,pulse;
    reg arm_key,notice,reported_notice,wrong;
    wire [1:0] ticket,assigned,leased;
    wire [2:0] situation,event_out,stage,phase,flow;
    wire [7:0] enrolled=8'hd9,approved_load=8'h31,draft_a=8'h2a,draft_b=8'h71;
    wire [12:0] tag=13'h1221;
    wire [7:0] draft,resident;
    wire ready,wr,closed,load_write,bound,confirm,can_assign,writer_reset_n,launch,match_card,submit_cue;
    wire [18:0] update;
    wire [5:0] effects,proposal,show;
    wire [5:0] seen=wrong?(show==2?16:2):show;
    reg [18:0] journal,next_word;
    post_writer #(.STYLE(STYLE),.MODE(MODE)) device(.*);
    reg [1:0] old;
    reg [2:0] middle;
    integer handle,i,t,n,ok,trace,matched,cues,cards,votes,writes,starts,amount,mask,launches;
    reg [127:0] packed_input;
    initial begin
        handle=$fopen("drive.txt","r");clk=0;amount=0;
        while(!$feof(handle))begin
            ok=$fscanf(handle,"%d %d %d",t,n,trace);
            if(ok==3)begin
                journal=19'h01401;matched=0;cues=0;cards=0;votes=0;writes=0;starts=0;mask=0;launches=0;
                for(i=0;i<n;i=i+1)begin
                    if($fscanf(handle,"%h",packed_input)!=1)$fatal(1,"short test");
                    DRIVEN=packed_input;
                    #3;old=deny;deny=deny|pulse;#2;middle=situation;deny=old;#3;
                    if(draft!==(helper?draft_b:draft_a))$fatal(1,"draft");
                    if(trace && i>0)$display("pin %0d %0d %h",t,i,SENSED);
                    if(launch)launches=launches+1;
                    if(match_card)matched=matched+1;
                    if(submit_cue)cues=cues+1;
                    if(|show)cards=cards|show;
                    if(confirm)begin
                        if(!button || seen!=proposal || !sample_ok || journal!=19'h01401)
                            $fatal(1,"press");
                        votes=votes+1;
                    end
                    if(wr)begin
                        if(journal!=19'h01401 || !votes || (update!=19'h21402 && update!=19'h61402))$fatal(1,"write");
                        writes=writes+1;
                    end
                    if(|effects)begin
                        if(!writes || (effects!=2 && effects!=16) || journal!=(effects==2?19'h21402:19'h61402))
                            $fatal(1,"effect");
                        starts=starts+1;mask=mask|effects;
                    end
                    next_word=(wr && durable)?update:journal;
                    clk=1;#2;journal=next_word;clk=0;#2;
                end
                if(starts>1||writes>1||votes>1||cues>1)$fatal(1,"spent twice");
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    t,n,launches,matched,cues,cards,votes,writes,mask,journal);
                amount=amount+1;
            end else if(!$feof(handle))$fatal(1,"bad header");
        end
        $display("PASS %0d %0d %0d",STYLE,MODE,amount);$finish;
    end
endmodule
