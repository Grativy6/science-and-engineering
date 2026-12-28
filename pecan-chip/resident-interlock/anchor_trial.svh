    reg [6:0] parent,first,second,queued;
    reg held_side;
    reg slot,wrong_id,reload,off,stop_ref;
    reg [6:0] trial_mask;
    wire [6:0] inside_read=parent ^ corrupt;
    wire [6:0] card_read=(slot?second:first) ^ corrupt;
    wire [7:0] card_label=wrong_id ? 8'hda:8'hd9;
    wire reader_step=!off,ref_ok=!stop_ref,data_ready=readable;
    wire [6:0] inside_set,card_set;
    wire [6:0] aggregate=inside_set|card_set;
    wire [6:0] sampled=(inside_read & trial_mask) | (card_read & ~trial_mask);
    sealed_ink dut(.*);
    reg [6:0] stored,cmd_local,cmd_card;
    reg voted;
    integer f,t,i,n,trace,ok,amount,commands,votes,starts,first_on,second_on,observed;
    reg [127:0] drv,visible;
    reg [5:0] early;
    reg [6:0] first_home;
    reg check_edges;
    always @(posedge effects[0] or posedge effects[3])if(check_edges)observed=observed+1;
    initial begin
        f=$fopen("commands.txt","r");clk=0;amount=0;check_edges=0;
        while(!$feof(f))begin
            ok=$fscanf(f,"%d %d %d %d",t,n,trace,trial_mask);
            if(ok==4)begin
                parent=0;first=0;second=0;queued=0;held_side=0;
                first_on=-1;second_on=-1;votes=0;commands=0;starts=0;observed=0;first_home=0;
                for(i=0;i<n;i=i+1)begin
                    if($fscanf(f,"%h",drv)!=1)$fatal(1,"input");
                    DRIVE=drv;
                    #2;
                    check_edges=1;
                    if((corrupt & (corrupt-1'b1))!=0)$fatal(1,"read model");
                    if(|(inside_set & ~trial_mask) || |(card_set & trial_mask))$fatal(1,"outside mask");
                    if((aggregate & (aggregate-1'b1))!=0 || (off && |aggregate))$fatal(1,"wrong strobe");
                    if(|aggregate)commands=commands+1;
                    voted=confirm && reader_step;
                    if(voted)votes=votes+1;
                    if(i>0 && !main_ok && !reload)first_home=parent;
                    cmd_local=inside_set;cmd_card=card_set;
                    // The exposed controller projection, including its selected data
                    // value, but excluding the fixture's raw, unselected banks.
                    stored=sampled;
                    visible={assigned,can_assign,draft,ready,closed,load_write,bound,confirm,show,event_out,aggregate,stored};
                    early=show;
                    clk=1;#1;
                    if(occupied && (run?settle:last_set) && !drop)begin
                       parent=parent|(queued & trial_mask);
                       if(held_side)second=second|(queued & ~trial_mask);else first=first|(queued & ~trial_mask);
                    end
                    if(!run || settle)queued=0;
                    if(|(cmd_local|cmd_card))begin queued=cmd_local|cmd_card;held_side=slot;end
                    // Destructive local replacement is deliberately outside the model.
                    if(reload)begin
                        if(run)$fatal(1,"fixture replacement only while off");
                        first_home=parent;parent=0;
                    end
                    #3;
                    if(|effects)begin
                       if(effects!=1 && effects!=8)$fatal(1,"address");
                       if(starts==0)first_on=i;else second_on=i;
                       starts=starts+1;
                    end
                    if(trace)$display("row %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        t,i,slot,parent,first,second,stored,cmd_local,cmd_card,early,voted,effects,visible,corrupt,card_label,draft);
                    clk=0;#2;
                end
                check_edges=0;
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",t,trial_mask,
                    votes,commands,starts,observed,first_on,second_on,first_home,parent,first,second);
                amount=amount+1;
            end else if(!$feof(f))$fatal(1,"header");
        end
        $display("PASS %0d",amount);
        $finish;
    end
endmodule
