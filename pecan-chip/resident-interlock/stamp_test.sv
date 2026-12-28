// Delay, simultaneous wire damage, and same-label return controls.
// The one simulation-unit link delay purposely separates the two endpoint
// transitions. Its duration is arbitrary. Packets settle before sampling.
module stamp_test #(parameter integer K=1,MODE=0,RAW=0,W=MODE==1?4:K+4,N=1<<K);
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
    wire [W-1:0] sent,packet;
    wire sample_ok;
    reg [W-1:0] fault,bookmark;
    reg [W*N-1:0] history;
    integer delay,keep;
    wire [W-1:0] previous=history >> ((delay-1)*W);
    wire [W-1:0] message=keep ? bookmark : delay==0 ? sent:previous;
    assign #1 packet=message^fault;
    always @(posedge clk)history<=(history<<W)|sent;
    stamp_tx #(.K(K),.MODE(MODE)) transmitter(clk,main_ok,surface,sent);
    timed_reader #(.K(K),.MODE(MODE),.RAW(RAW)) dut(.*);
    review #(.STYLE(1)) direct(.helper(!helper),.journal(journal2),.seen(surface),
       .draft(d2),.resident(r2),.ready(ready2),.wr(wr2),.closed(closed2),.load_write(l2),
       .bound(b2),.confirm(ok2),.update(u2),.effects(e2),.proposal(p2),.show(sh2),
       .event_out(o2),.stage(s2),.phase(f2),.*);
    integer i,j,u,a,h,g,step,press,where,issued,spent,result,yes2,paid2,out2,story;
    integer cycles,visited,glitches,record,pulse;
    integer src1,arr1,mod1,status1,preclock,postclock;
    always @(negedge sample_ok)begin
        if(main_ok && (phase==4 || phase==5))glitches=glitches+1;
    end
    task automatic tick;
        begin
            #3;
            if(pulse)begin owner_live=0;#1;owner_live=1;end
            #2;
            if(draft===d2)$fatal(1,"equal drafts");
            if(step>=0 && step==where)begin
                src1=sent;arr1=packet;mod1=message;status1=sample_ok;
            end
            if(main_ok && bound && !RAW && MODE==0 && !keep && delay<N)
                if(sample_ok!==((delay==0)&&(fault==0)))$fatal(1,"date or integrity");
            if(record && step>=0)
                $display("frame %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    step,phase,surface,show,sent,message,packet,sample_ok,button,
                    confirm,wr,effects,ok2,wr2,e2,event_out,o2,journal,
                    owner_live,pulse,delay,fault,keep,helper,cycles);
            if(confirm)issued=issued+1;
            if(wr)spent=spent+1;
            if(effects)begin
                if(result!=0 || effects!=(1<<i))$fatal(1,"repeat or reroute");
                result=effects;
            end
            if(ok2)yes2=yes2+1;
            if(wr2)paid2=paid2+1;
            if(e2)out2=e2;
            next_word=wr?update:journal;next_word2=wr2?u2:journal2;
            clk=1;#3;journal=next_word;journal2=next_word2;
            #1;clk=0;#2;cycles=cycles+1;
        end
    endtask
    task automatic start;
        integer piece;
        begin
            main_ok=0;clk=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;
            command=0;button=0;cue_valid=1;when_code=1;policy=63;withdraw=0;
            surface=0;fault=0;delay=0;step=-1;pulse=0;keep=0;
            owner_live=1;panel_ok=1;durable=1;helper=0;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;
            spent=0;issued=0;result=0;yes2=0;paid2=0;out2=0;glitches=0;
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
    task automatic trial(input integer extra,input integer slot,input integer stale,input integer mask,input integer swap,input integer demo);
        integer want,yes,alt,live;
        begin
            record=demo>=0;story=demo;cycles=0;
            journal=19'h01401;journal2=journal;where=slot+(slot>=3?extra:0);press=3+extra;
            if(record)$display("begin %0d %0d %0d %0d %0d %0d",story,i,press,where,stale,mask);
            start();
            if(demo==4)begin
                // Issue a real first offer, leave both grants open, save
                // the intact reading, and then lose power before any vote.
                for(step=0;step<=press;step=step+1)begin
                    command=step==0?3:0;surface=step<2?0:(1<<i);helper=step>=2;
                    if(step==press)begin #3;bookmark=sent;preclock=cycles;end
                    tick();
                end
                if(issued||spent||result||journal!=19'h01401)$fatal(1,"old grant");
                $display("cut %0d %0d %0d",preclock,bookmark,journal);
                start();
            end
            for(step=0;step<=press+4;step=step+1)begin
                command=step==0?3:0;helper=step>=2;button=step==press;
                surface=step<2?0:(1<<i);
                if(step==where && swap)surface=(1<<((i+2)%6));
                fault=step==where?mask:0;delay=step==where?stale:0;
                keep=step==where && demo==4;
                pulse=step==where && (demo==5 || demo==6);
                owner_live=!(step==where && demo==7);
                if(step==where)postclock=cycles;
                tick();
            end
            if(spent!=issued||issued>1||result&&!spent||paid2!=yes2)$fatal(1,"commit");
            if((journal!=19'h01401)!=spent || (journal2!=19'h01401)!=paid2)$fatal(1,"persistent");
            if(record)begin
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",demo,issued,spent,result,yes2,paid2,out2,
                          journal,glitches,demo==4?postclock-preclock:stale);
            end else begin
                want=stale==0 && mask==0;
                yes=(want && (!swap || slot==0)) || slot>3;
                live=slot>=6 || (want && (!swap || slot==0));
                alt=slot==0||slot>=6||!swap;
                if(yes2!=(alt||slot>3)||out2!=(alt<<i))$fatal(1,"direct");
                if(issued!=yes||result!=(live<<i))$fatal(1,"trial %d %d %d %d %d %d %d %d",i,extra,slot,stale,mask,swap,issued,result);
                $display("trial %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    i,extra,slot,stale,mask,swap,src1,mod1,arr1,status1,issued,spent,result,yes2,out2);
                visited=visited+1;
            end
        end
    endtask
    initial begin
        i=0;visited=0;
        trial(0,3,0,0,0,0);                         // legitimate
        trial(0,3,1,0,1,1);                         // one old
        trial(0,3,1,8,1,2);                         // one old + one flip
        trial(N-1,3,N,0,1,3);                       // same phase
        trial(0,3,0,0,1,4);                         // identical restart
        trial(0,4,0,0,0,5);                         // raw owner dips in seal
        trial(0,2,0,0,0,6);                         // raw owner dips before press
        trial(0,5,0,0,0,7);                         // final stop
        trial(0,4,1,0,0,8);                         // delay during write
        trial(0,5,1,0,0,9);                         // delay during check
        if(MODE==0&&!RAW)begin
            for(i=0;i<6;i=i+1)for(j=0;j<N;j=j+1)for(u=0;u<7;u=u+1)
            for(a=0;a<N;a=a+1)for(h=0;h<=W;h=h+1)for(g=0;g<2;g=g+1)
                trial(j,u,a,h==0?0:(1<<(h-1)),g,-1);
        end
        $display("PASS %0d %0d %0d %0d",K,MODE,RAW,visited);
        $finish;
    end
endmodule
