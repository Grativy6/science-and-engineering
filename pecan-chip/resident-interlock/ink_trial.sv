// A single, private and permanently associated bank. Only this simulated
// memory changes raw, with rollback enabled solely as a failing control.
// pending records a sampled programming pulse. It may be lost or take
// effect on the last powered edge. A busy macro is never read as quiet.
module ink_trial #(parameter integer W=5,FAULT=0);
    reg clk,main_ok,present,part_valid,finish,replace,arm_key,turn,button;
    reg [1:0] part,part_data,recipient,source,target,deny,work,meal,cancel_name,suggestion;
    reg contact,sensor_ok,relay,owner_live,panel_ok,sample_ok,helper,set_map,back;
    reg [2:0] u,v,pulse;
    reg [5:0] policy,withdraw;
    reg [7:0] enrolled;
    reg readable,cmd_ready,settle,last_set,drop,lost_ack,phantom,rollback,wrong;
    reg [4:0] corrupt;
    reg [W-1:0] raw,pending,next_raw,next_pending;
    wire [W-1:0] reading=raw^corrupt[W-1:0];
    wire [7:0] draft_a=8'h2a,draft_b=8'h71,approved_load=8'h31;
    wire [12:0] tag=13'h1221;
    wire run=main_ok && present;
    wire occupied=|pending;
    wire ack=phantom || (run && occupied && settle && !lost_ack);
    wire [W-1:0] program_bit;
    wire [1:0] assigned,ticket,step;
    wire [7:0] draft,resident;
    wire [5:0] effects,show,proposal;
    wire [5:0] seen=wrong?(show==1?8:1):show;
    wire [2:0] event_out,stage,phase,situation,flow;
    wire closed,ready,wr,load_write,bound,confirm,launch,wants,send_cue,notice,listening,can_assign;
    wire [18:0] update,journal;
    wire seal_done,durable,open_seen,target_b;
    wire [3:0] storage_stage;
    ink_top #(.W(W),.FAULT(FAULT)) system_under_test(.*);
    reg [1:0] held;
    reg live,panel,supply;
    integer t,n,trace,i,amount,f,ok,granted,programs,joins,mask,starts,firstout,secondout,prefix;
    reg [127:0] drv,observation;
    initial begin
        f=$fopen("commands.txt","r");clk=0;amount=0;
        while(!$feof(f))begin
            ok=$fscanf(f,"%d %d %d",t,n,trace);
            if(ok==3)begin
                raw=0;pending=0;granted=0;programs=0;mask=0;joins=0;
                starts=0;firstout=-1;secondout=-1;prefix=-1;
                for(i=0;i<n;i=i+1)begin
                    if($fscanf(f,"%h",drv)!=1)$fatal(1,"short case");
                    DRIVE=drv;
                    #2;live=owner_live;held=deny;panel=panel_ok;supply=sensor_ok;
                    case(pulse)
                      1:deny=held|1;
                      2:deny=held|2;
                      3:sensor_ok=0;
                      4:owner_live=0;
                      5:panel_ok=0;
                      default:;
                    endcase
                    #2;deny=held;owner_live=live;panel_ok=panel;sensor_ok=supply;#3;
                    if(draft!==(helper?draft_b:draft_a))$fatal(1,"helper mux");
                    if(confirm)begin
                        if(!button || seen!=proposal || !sample_ok || !open_seen)$fatal(1,"press");
                        granted=granted+1;
                    end
                    if(program_bit!=0)begin
                        if(!run || occupied || !cmd_ready || !wr || !granted ||
                           |(program_bit&(program_bit-1'b1)))$fatal(1,"pulse");
                        programs=programs+1;
                    end
                    if(durable)joins=joins+1;
                    next_pending=(!run || settle)?0:pending;
                    if(|program_bit)next_pending=program_bit;
                    next_raw=raw;
                    if(!drop && occupied && (run?settle:last_set))next_raw=raw|pending;
                    if(rollback)next_raw=0;
                    observation=SENSE;
                    clk=1;#1;raw=next_raw;pending=next_pending;#3;
                    if(!run && i>0 && prefix<0)prefix=raw;
                    if(|effects)begin
                        if(effects!=1 && effects!=8)$fatal(1,"bad output address");
                        if(FAULT==0 && !rollback && raw!=(W==2?(effects==1?1:2):W==3?(effects==1?3:5):(effects==1?7:25)))
                            $fatal(1,"not durable %0d/%0d",t,i);
                        if(starts==0)firstout=i;else secondout=i;
                        starts=starts+1;mask=mask|effects;
                    end
                    if(trace)$display("edge %0d %0d %h %0d %0d",t,i,observation,raw,effects);
                    clk=0;#2;
                end
                $display("result %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",t,granted,programs,joins,raw,starts,mask,firstout,secondout,prefix);
                amount=amount+1;
            end else if(!$feof(f))$fatal(1,"input");
        end
        $display("PASS %0d %0d %0d",W,FAULT,amount);$finish;
    end
endmodule
