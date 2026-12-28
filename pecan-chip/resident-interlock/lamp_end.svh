    wire expiry,expired,captured,window_live;
    wire [2:0] credit;
    wire [1:0] cost;
    reg ref_clk,ref_ok;
    reg [1:0] edges;
    wire [5:0] visible;
    supervised_ink #(.MODE(MODE),.EXTRA(EXTRA)) dut(.*);
    integer f,t,i,n,trace,ok,amount,votes,ref_edges,elapsed,raw_edges,lit,first_lit,highs,first_trip;
    integer held,kept,rises,falls,peak,ctrl_edges,real_vote,old,delta;
    reg [127:0] drv;
    reg [5:0] before_light;
    reg check_edges;
    always @(posedge visible[0] or posedge visible[3])if(check_edges)rises=rises+1;
    always @(negedge visible[0] or negedge visible[3])if(check_edges)falls=falls+1;
    initial begin
        f=$fopen("commands.txt","r");clk=0;ref_clk=0;check_edges=0;amount=0;
        while(!$feof(f))begin
            ok=$fscanf(f,"%d %d %d",t,n,trace);
            if(ok==3)begin
                check_edges=0;raw=0;pending=0;
                votes=0;ref_edges=0;elapsed=0;raw_edges=0;lit=0;first_lit=-1;
                highs=0;first_trip=-1;held=0;kept=0;rises=0;falls=0;peak=0;
                ctrl_edges=0;real_vote=-1;old=0;delta=0;
                for(i=0;i<n;i=i+1)begin
                    if($fscanf(f,"%h",drv)!=1)$fatal(1,"input");
                    DRIVE=drv;
                    #4;
                    if(i==0)check_edges=1;
                    before_light=visible;
                    if((visible&~effects)!=0)$fatal(1,"early authority");
                    if(draft!==(helper?draft_b:draft_a))$fatal(1,"helper");
                    if(edges[1])begin
                        ref_edges=ref_edges+1;
                        if(votes)elapsed=elapsed+1;
                    end
                    if(edges[0] && confirm)begin
                        real_vote=i;votes=votes+1;
                    end
                    next_pending=pending;next_raw=raw;
                    if(edges[0])begin
                        next_pending=(!run || settle)?0:pending;
                        if(|program_bit)next_pending=program_bit;
                        if(!drop && occupied && (run?settle:last_set))next_raw=raw|pending;
                        ctrl_edges=ctrl_edges+1;
                    end
                    clk=edges[0];ref_clk=edges[1];#2;
                    raw=next_raw;pending=next_pending;#3;
                    if(visible & ~effects)$fatal(1,"output enlarged");
                    if(visible && !old)begin first_lit=first_lit<0?i:first_lit;lit=lit+1;end
                    if(visible)begin
                        highs=highs+1;
                        if(!votes || raw!=(visible==1?15:113))$fatal(1,"lamp without grant");
                    end
                    if(effects)raw_edges=raw_edges+1;
                    if(expired && first_trip<0)first_trip=i;
                    if(trace)$display("obs %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        t,i,edges,ctrl_edges,elapsed,real_vote,raw,effects,visible,before_light,
                        window_live,captured,expired,ticket,phase,rises);
                    old=visible;clk=0;ref_clk=0;#2;
                end
                check_edges=0;
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",t,n,real_vote,ref_edges,raw,
                    raw_edges,lit,highs,first_lit,first_trip,rises,falls);
                amount=amount+1;
            end else if(!$feof(f))$fatal(1,"header");
        end
        $display("PASS %0d %0d %0d",MODE,EXTRA,amount);
        $finish;
    end
endmodule
