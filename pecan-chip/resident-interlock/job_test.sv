// Six routes, two private assignments, identical cancellation utterances.
// All words here have already been classified by the local owner interface.
module job_test #(parameter integer MODE=0);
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
    reg set_map,back;
    reg [1:0] work,meal,cancel_name,suggestion;
    wire [1:0] assigned;
    wire can_assign;
    job_gate #(.MODE(MODE)) dut(.*);
    integer i,j,k,l,b,e,s,issued,spent,result,frames,trace,mark,oldname,midname,postname;
    integer record_before,record_after,binds;
    task automatic cycle(input integer stop,input integer gap);
        begin
            #3;oldname=assigned;
            if(gap==0)cancel_name=stop;
            #2;if(gap==0)begin midname=assigned;cancel_name=0;end
            #2;clk=0;#2;
            if(gap>0)cancel_name=stop;
            #2;if(gap>0)midname=assigned;
            if(gap==1)cancel_name=0;
            #2;postname=assigned;
            if(s==mark)begin record_before=oldname;record_after=postname;end
            if(draft!==(helper?draft_b:draft_a))$fatal(1,"draft selection");
            if(MODE==0 && (assigned==3 || assigned&&can_assign))$fatal(1,"map");
            if(trace)$display("row %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
               s,phase,set_map,work,meal,back,stop,oldname,midname,postname,can_assign,
               suggestion,command,show,button,confirm,proposal,wr,effects,journal,helper,draft,event_out,seen);
            if(confirm)issued=issued+1;
            if(set_map)binds=binds+1;
            if(proposal && (!confirm || proposal!=(1<<i)))$fatal(1,"wrong source");
            if(wr)begin
                if(journal!=19'h01401 || update[15:0]!=16'h1402 ||
                  update[18:16]!=(i>=3?i+2:i+1))$fatal(1,"wrong write");
                spent=spent+1;
            end
            if(effects)begin
                if(result!=0 || effects!=(1<<i))$fatal(1,"wrong action");
                result=effects;
            end
            next_word=wr?update:journal;
            clk=1;#2;journal=next_word;cancel_name=0;#2;
        end
    endtask
    task automatic boot(input integer hold_key);
        integer n;
        begin
            trace=0;s=-20;main_ok=0;clk=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;
            command=0;button=0;cue_valid=1;when_code=1;policy=63;withdraw=0;
            seen=0;durable=1;helper=0;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;journal=19'h01401;
            set_map=hold_key;back=0;work=j;meal=3-j;cancel_name=0;
            owner_live=1;panel_ok=1;sample_ok=1;
            issued=0;spent=0;result=0;binds=0;
            choice=1+i%3;subject=i>=3?2:1;
            cycle(0,1);main_ok=1;replace=1;cycle(0,1);replace=0;cycle(0,1);
            for(n=0;n<4;n=n+1)begin
                part=n;part_data=(8'he4>>(2*n))&3;part_valid=1;cycle(0,1);
            end
            part_valid=0;finish=1;cycle(0,1);finish=0;repeat(4)cycle(0,1);
            if(!bound||!ready||phase!=0||show||spent||issued||result||assigned||can_assign==hold_key)$fatal(1,"boot");
        end
    endtask
    task automatic walk(input integer at,input integer stopped,input integer gap,input integer hint,input integer demo);
        begin
            mark=at;suggestion=hint;boot(demo==10);
            trace=demo!=0;
            if(trace)$display("begin %0d %0d %0d %0d",i,j,demo,at);
            if(demo==7||demo==8||demo==9||demo==14)begin
                s=-5;set_map=1;cycle(0,1);
                s=-4;set_map=0;command=1;cycle(0,1);
                s=-3;command=2;cycle(0,1);
                s=-2;command=0;set_map=demo==14;cycle(j,1);
                s=-1;back=demo==7;cycle(0,1);
                back=0;
                if(demo==8||demo==9)begin work=3-j;meal=j;end
            end
            if(demo==6)meal=work;
            for(s=0;s<11;s=s+1)begin
                set_map=(s==0 && demo!=4 && demo!=5 && demo!=7)||demo==14;
                button=s==6 || (demo==15 && s==0);
                back=(demo==5 && s==0)||(demo==12 && s==5);
                command=s>=1 && s<=3 && !(demo==8 && s<=2) ? s:0;
                if(demo==11 && s==4)begin work=3-j;meal=j;end
                helper=s>=4;seen=s<5?0:(1<<i);
                cycle(s==at?stopped:0,gap);
            end
            if(spent!=issued||issued>1||(result&&!spent))$fatal(1,"order");
            if(trace)$display("end %0d %0d %0d %0d %0d %0d",demo,issued,spent,result,journal,binds);
            else $display("test %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                 i,j,at,stopped,gap,hint,record_before,record_after,issued,spent,result,journal);
        end
    endtask
    initial begin
        frames=0;
        for(i=0;i<6;i=i+1)for(j=1;j<=2;j=j+1)begin
            for(k=1;k<=9;k=k+1)for(l=0;l<4;l=l+1)for(b=0;b<3;b=b+1)for(e=0;e<4;e=e+1)begin
                walk(k,l,b,e,0);frames=frames+1;
            end
            walk(5,1,1,3-j,1);    // same cancel mip
            walk(5,2,1,3-j,2);    // same cancel tav
            walk(5,0,1,3-j,3);    // normal request
            walk(0,1,1,3-j,4);    // no owner bind, readiness attacked
            walk(0,0,1,3-j,5);    // presence only
            walk(0,0,1,3-j,6);    // duplicate names
            walk(0,0,1,j,7);      // cancellation then return
            walk(0,0,1,j,8);      // fresh binding, stale proposal
            walk(0,0,1,j,9);      // fresh binding, new local cue
            walk(0,0,1,3-j,10);   // bind held across reset
            walk(5,j,1,3-j,11);   // label inputs exchanged after bind
            walk(5,0,1,3-j,12);   // still here
            walk(8,j,1,3-j,13);   // final cancellation
            walk(0,0,1,j,14);     // held map key during withdrawal
            walk(0,0,1,3-j,15);   // action button held while binding
        end
        $display("PASS %0d %0d",MODE,frames);$finish;
    end
endmodule
