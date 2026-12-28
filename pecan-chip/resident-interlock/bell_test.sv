// Synthetic local measurements and contact samples. The grant word is an
// independent storage element. Restore it only at the start of a new trial.
module bell_test #(parameter integer MODE=0);
    reg clk,main_ok,replace,part_valid,finish,turn,button,owner_live,panel_ok,sample_ok;
    reg [1:0] part,part_data,recipient,work,meal,cancel_name,suggestion,source,target,deny;
    reg [5:0] policy,withdraw;
    reg durable,helper,set_map,back,arm_key,contact,sensor_ok,relay,wrong;
    reg [2:0] u,v,pulse;
    reg [7:0] enrolled;
    wire [7:0] draft_a=8'h2a,draft_b=8'h71,approved_load=8'h31;
    wire [12:0] tag=13'h1221;
    wire [7:0] draft,resident;
    wire [5:0] effects,show,proposal;
    wire [5:0] seen=wrong?(show==1?8:1):show;
    wire [2:0] event_out,stage,phase,situation,flow;
    wire [1:0] ticket,assigned;
    wire closed,ready,wr,load_write,bound,confirm,launch,wants,send_cue,notice,listening,can_assign;
    wire [18:0] update;
    reg [18:0] journal,next_word;
    local_bell #(.MODE(MODE)) dut(.*);
    integer t,n,trace,i,amount,f,ok,launches,asked,cues,card,yes,writes,outcome;
    reg [127:0] drv;
    reg [1:0] held;
    reg [2:0] during_stop;
    reg old,live,supply;
    initial begin
        f=$fopen("drive.txt","r");clk=0;amount=0;
        while(!$feof(f))begin
            ok=$fscanf(f,"%d %d %d",t,n,trace);
            if(ok==3)begin
                launches=0;asked=0;cues=0;card=0;yes=0;writes=0;outcome=0;
                journal=19'h01401;
                for(i=0;i<n;i=i+1)begin
                    if($fscanf(f,"%h",drv)!=1)$fatal(1,"short test");
                    DRIVE=drv;
                    #3;held=deny;old=contact;live=owner_live;supply=sensor_ok;
                    case(pulse)
                      1:deny=held|1;
                      2:deny=held|2;
                      3:sensor_ok=0;
                      4:owner_live=0;
                      5:contact=!contact;
                      default:;
                    endcase
                    #2;during_stop=situation;deny=held;contact=old;owner_live=live;sensor_ok=supply;#3;
                    if(draft!==(helper?draft_b:draft_a))$fatal(1,"draft");
                    if(trace && i!=0)$display("pin %0d %0d %h",t,i,SENSE);
                    if(launch)begin
                        launches=launches+1;
                        if(!bound || resident!=8'he4 || !sensor_ok)$fatal(1,"image");
                        if((MODE==0||MODE==1)&&wants!==({1'b0,u}>{1'b0,v,1'b0}+4'd1))$fatal(1,"policy");
                    end
                    if(wants)asked=asked+1;
                    if(send_cue)cues=cues+1;
                    if(show!=0)card=card|show;
                    if(confirm)begin
                        if(!button || seen!=proposal || !sample_ok || journal!=19'h01401)$fatal(1,"review");
                        yes=yes+1;
                    end
                    if(wr)begin
                        if(!yes || journal!=19'h01401 || (update!=19'h11402 && update!=19'h51402))$fatal(1,"spend");
                        writes=writes+1;
                    end
                    if(effects!=0)begin
                        if(outcome!=0 || !writes || (effects!=1 && effects!=8) ||
                           journal!=(effects==1?19'h11402:19'h51402))$fatal(1,"release");
                        outcome=effects;
                    end
                    next_word=wr && durable ? update:journal;
                    clk=1;#2;journal=next_word;clk=0;#2;
                end
                if(writes>1 || yes>1)$fatal(1,"spent twice");
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d",t,launches,asked,cues,card,yes,writes,outcome,journal);
                amount=amount+1;
            end else if(!$feof(f))$fatal(1,"header");
        end
        $display("PASS %0d %0d",MODE,amount);$finish;
    end
endmodule
