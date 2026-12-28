    wire [6:0] program_bit;
    reg [5:0] sense_value;
    reg forced_read,reader_step,ref_ok;
    wire [5:0] seen=forced_read?sense_value:show;
    wire [5:0] card,lamp;
    wire [4:0] remaining;
    wire [2:0] credit;
    wire [1:0] cost;
    wire recorded,valid_then,matched,duplicate,may_program,vote,expiry;
    click_reader #(.KIND(KIND),.STAGES(STAGES)) dut(.*);
    integer f,n,t,trace,idx,instant,delay_ticks,clock_edge,prior_time,slot;
    integer votes,lit,rises,commands,first_seen,stamp,voted_at,wrote_at,start_at,count;
    reg [127:0] vector;
    reg [6:0] strobe;
    reg [5:0] before_seen,before_show;
    reg next_button,before_vote,active;
    always @(posedge lamp[0] or posedge lamp[3])if(active)rises=rises+1;
    initial begin
        f=$fopen("events.txt","r");clk=0;button=0;active=0;count=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %d %d",t,n,trace)==3)begin
                active=0;raw=0;pending=0;button=0;
                votes=0;lit=0;rises=0;commands=0;first_seen=-1;stamp=-1;
                voted_at=-1;wrote_at=-1;start_at=-1;prior_time=-3;
                for(idx=0;idx<n;idx=idx+1)begin
                    if($fscanf(f,"%d %d %h",instant,clock_edge,vector)!=3)$fatal(1,"drive");
                    // Each timestamp is in coarse fixture slots. Settle the
                    // panel and other inputs before either edge. Never resolve
                    // an analog tie by SystemVerilog event scheduling.
                    delay_ticks=(instant-prior_time)*16-9;
                    if(delay_ticks<1)$fatal(1,"order");
                    #(delay_ticks);
                    DRIVE=vector;
                    #2;before_seen=seen;before_show=show;
                    button=next_button;
                    #2;active=1;strobe=0;before_vote=0;
                    if(duplicate && KIND==0 && may_program)$fatal(1,"duplicate");
                    if(clock_edge)begin
                        if(vote)begin votes=votes+1;voted_at=instant;before_vote=1;end
                        if(|program_bit)begin
                            if(!run || !reader_step || !cmd_ready || occupied || ack)$fatal(1,"illegal program");
                            if(KIND==0 && (!recorded || !matched || !valid_then || card!=show))$fatal(1,"early program");
                            strobe=program_bit;if(!commands)wrote_at=instant;commands=commands+1;
                        end
                        next_pending=pending;next_raw=raw;
                        if(reader_step)begin
                            next_pending=(!run || settle)?0:pending;
                            if(|program_bit)next_pending=program_bit;
                            if(!drop && occupied && (run?settle:last_set))next_raw=raw|pending;
                        end
                        clk=1;#1;raw=next_raw;pending=next_pending;
                    end else #1;
                    #2;
                    if(recorded && first_seen<0)begin first_seen=instant;stamp=card;end
                    if(clock_edge && |lamp)begin
                        lit=lit+1;start_at=instant;
                        if(lamp!=1 && lamp!=8)$fatal(1,"invalid action");
                        if(raw!=(lamp==1?15:113))$fatal(1,"wrong bank");
                    end
                    if(trace)$display("obs %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        t,idx,instant,clock_edge,before_show,before_seen,button,sample_ok,recorded,card,valid_then,matched,
                        duplicate,before_vote,strobe,raw,lamp,phase,draft,remaining);
                    clk=0;#2;prior_time=instant;
                end
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                  t,first_seen,stamp,recorded,card,valid_then,matched,duplicate,votes,voted_at,commands,wrote_at,raw,lit,start_at);
                if(lit!=rises)$fatal(1,"hidden transition");
                count=count+1;
            end
        end
        $display("PASS %0d",count);$finish;
    end
endmodule
