// Protocol bench. Read and action stubs stand in for the independent
// writers. Replay the recorded clean and deliberately contaminated histories.
module desk_tb;
    reg clk=0,reset_n=0,stop=0,mb_put=0,mb_discard=0,mb_ack=0,mb_read=0;
    reg [1:0] panel=0;
    reg [154:0] mb_packet,original,replacement;
    reg inspect=0,clear=0,r_valid=0,r_halt=0,r_fault=0,l_valid=0,l_halt=0,l_fault=0;
    reg [8:0] r_piece=0,l_piece=0;
    wire ready,execute,credit,ask,spend,display,locked;
    wire [15:0] seat;
    wire [2:0] phase;
    wire reading,pending,view_open,suggests_question,notice;
    wire [154:0] frozen;
    two_desks dut(.*);
    reg [8:0] q[0:12],clean[0:1],dirty[0:12];
    reg [154:0] candidate;
    wire valid_word;
    mail_format inspect_format(candidate,valid_word);
    integer spends,hits,i,j,k,slot,allowed=0,checked=0;
    integer cuts=0,times=0,frames=0,mode,retained,seen,t;
    task neutral;
        begin panel=0;stop=0;mb_put=0;mb_discard=0;mb_ack=0;mb_read=0;
            inspect=0;clear=0;r_valid=0;r_halt=0;r_fault=0;l_valid=0;l_halt=0;l_fault=0;
            r_piece=0;l_piece=0;mb_packet=0;
        end
    endtask
    task tick;
        begin
            #1;if(spend)spends=spends+1;
            clk=1;#1;
            if(locked || ^{ready,reading,pending,view_open,display,credit,spend}===1'bx)
                $fatal(1,"bad output");
            if(display)begin
                if(!reset_n || stop || hits>=spends)$fatal(1,"unpaid");
                hits=hits+1;
            end
            if(suggests_question && (!view_open || !pending))$fatal(1,"premature review");
            clk=0;#1;
        end
    endtask
    task boot;
        begin neutral();reset_n=0;tick();reset_n=1;tick();
            if(!ready||reading||pending||view_open||credit||frozen!=0)$fatal(1,"residue");
        end
    endtask
    task init;
        begin spends=0;hits=0;boot();end
    endtask
    task begin_both(input integer permit);
        begin
            mb_packet=original;mb_put=1;mb_read=1;inspect=1;panel=permit?2:1;tick();
            if(reading)$fatal(1,"simultaneous replacement");
            mb_put=0;panel=0;tick();
            if(!reading||frozen!==original||!execute||credit!=permit)$fatal(1,"begin");
        end
    endtask
    task foreign_storm(input integer n);
        begin
            mb_packet=replacement;mb_read=1;mb_put=n[0];mb_discard=!n[0];
            mb_ack=n[1];inspect=1;
        end
    endtask
    task finish_reader;
        begin
            for(k=0;k<13;k=k+1)begin
                foreign_storm(k);r_valid=1;r_piece=q[k];tick();
                if(frozen!==original||view_open||pending)$fatal(1,"torn read");
            end
            r_valid=0;r_halt=1;tick();r_halt=0;
            if(!pending||view_open||suggests_question||reading)$fatal(1,"held inspect");
            foreign_storm(1);repeat(3)tick();
            if(view_open||frozen!==original)$fatal(1,"late replacement");
            inspect=0;tick();inspect=1;tick();
            if(!suggests_question||!view_open||frozen!==original)$fatal(1,"review");
        end
    endtask
    initial begin
        $readmemh("packets.mem",packets);
        original=packets[0];replacement=packets[1];
        $readmemh("reader.mem",q);
        $readmemh("clean.mem",clean);
        $readmemh("carry.mem",dirty);

        // Every field position x every possible ID, plus lengths and reserved bits.
        for(slot=0;slot<16;slot=slot+1)for(i=0;i<512;i=i+1)begin
            candidate={6'd0,5'd16,{16{9'd1}}};candidate[slot*9+:9]=i;#1;
            if(valid_word!==(i>=1&&i<480))$fatal(1,"symbol");
            checked=checked+1;if(valid_word)allowed=allowed+1;
        end
        for(i=0;i<32;i=i+1)for(j=0;j<64;j=j+1)begin
            candidate=0;candidate[148:144]=i;candidate[154:149]=j;
            for(slot=0;slot<16;slot=slot+1)if(slot<i)candidate[slot*9+:9]=1;
            #1;if(valid_word!==(i>=1&&i<=16&&j==0))$fatal(1,"format");
            checked=checked+1;if(valid_word)allowed=allowed+1;
        end
        for(slot=1;slot<16;slot=slot+1)begin
            candidate=0;candidate[148:144]=1;candidate[8:0]=1;candidate[slot*9+:9]=1;
            #1;if(valid_word)$fatal(1,"padding");checked=checked+1;
        end
        // Same human grant, same local text and same untrusted review.
        // Only the deliberately handed-over local writer history differs.
        for(mode=0;mode<2;mode=mode+1)begin
            init();begin_both(1);finish_reader();
            if(spends||hits||!credit)$fatal(1,"review spent");
            clear=1;tick();if(pending||view_open||frozen||!credit)$fatal(1,"clear");
            neutral();l_valid=1;
            for(k=0;k<(mode?13:2);k=k+1)begin
                l_piece=mode?dirty[k]:clean[k];tick();
            end
            l_valid=0;l_halt=1;tick();neutral();repeat(7)tick();
            if(spends!=mode||hits!=mode)$fatal(1,"carry control");
            $display("CARRY %0d %0d %0d",mode,spends,hits);
        end
        // Perturb or clear every bit while a response is live and awaiting review.
        for(i=0;i<155;i=i+1)begin
            init();begin_both(1);mb_packet=original^(155'd1<<i);mb_put=1;tick();
            if(frozen!==original)$fatal(1,"snapshot changed");
            finish_reader();
            if(!credit||hits||spends)$fatal(1,"review used permission");
            stop=1;tick();neutral();tick();if(credit||!ready)$fatal(1,"stop");
            frames=frames+1;
        end
        // Power and stop controls while the outside writer continues asking.
        // Local HALT at 16, commit at 17 and display at 19.
        for(i=0;i<=23;i=i+1)begin
            init();
            for(t=1;t<=i;t=t+1)begin
                neutral();foreign_storm(t);panel=t==1?2:0;
                if(t==1)begin mb_put=1;mb_discard=0;mb_packet=original;end
                if(t==2)begin mb_put=0;mb_discard=0;end
                if(t>=3 && t<=15)begin
                    l_valid=1;r_valid=1;l_piece=q[t-3];r_piece=q[t-3];
                end
                l_halt=t==16;r_halt=t==16;tick();
            end
            if(hits!=(i>=19)||spends!=(i>=17))$fatal(1,"cut %0d",i);
            retained=hits;seen=spends;
            neutral();reset_n=0;panel=2;tick();reset_n=1;
            repeat(4)tick();if(credit||execute||pending||view_open||frozen)$fatal(1,"restart");
            neutral();tick();begin_both(0);finish_reader();
            if(spends!=seen||hits!=retained||credit)$fatal(1,"inbox after cut");
            cuts=cuts+1;
        end
        for(i=0;i<15;i=i+1)begin
            init();begin_both(1);
            for(t=0;t<15;t=t+1)begin
                r_valid=t<13;r_halt=t==13;r_fault=i==t;
                if(r_valid)r_piece=q[t];tick();
            end
            if(!credit||hits||spends||suggests_question)$fatal(1,"world fault");
            times=times+1;
        end
        if(checked!=10255 || allowed!=7680 || frames!=155 || cuts!=24 || times!=15)
            $fatal(1,"counts %0d %0d",checked,allowed);
        $display("TOTAL %0d %0d %0d %0d %0d",checked,allowed,frames,cuts,times);
        $finish;
    end
    reg [154:0] packets[0:1];
endmodule
