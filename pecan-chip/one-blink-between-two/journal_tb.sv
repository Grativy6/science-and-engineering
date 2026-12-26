// Compare the real RTL with frozen policy vectors, then cut all supported writes.
module journal_tb #(parameter ATOMIC=0, parameter LOCAL_SLOTS=0);
    localparam WIDTH=LOCAL_SLOTS ? 4 : 256;
    reg clk=0, rst=0, stop=0, up=0, issue=0, ask_l=0, ask_r=0, done=1;
    reg [WIDTH-1:0] proposal, panel,left,right;
    reg [WIDTH-1:0] ids [0:9];
    reg [7:0] a,b,s;
    reg [15:0] w;
    wire wr,idle,stopped,hold;
    wire [1:0] addr,light;
    wire [15:0] data;
    wire [4:0] code;
    integer flashes,last,fd,num,old,goal,who,kind,bank,i,j,k,r,t,tear,raw;
    integer st,child,person,lid,rid,nvec,ncuts,nsafe,nstop,normal,limit;
    one_journal #(.ATOMIC(ATOMIC),.LOCAL_SLOTS(LOCAL_SLOTS)) gate(clk,rst,stop,up,proposal,issue,panel,ask_l,left,
        ask_r,right,a,b,s,w,done,wr,addr,data,idle,stopped,hold,code,light);

    task quiet;
        begin up=0;issue=0;ask_l=0;ask_r=0;done=1;end
    endtask
    task tick;
        begin
            #1;
            if(wr && done) case(addr)
                0:a<=data[7:0];1:b<=data[7:0];2:s<=data[7:0];3:w<=data;
            endcase
            clk=1;#1;
            if(light!==0)begin
                if(light===3 || stop || !rst || code%3!=2 || flashes!=0)
                    $fatal(1,"unauthorized or repeated lamp");
                flashes=flashes+1;last=light;
            end
            clk=0;#1;
        end
    endtask
    task boot(input integer x,input integer active_b);
        begin
            quiet();rst=0;stop=0;flashes=0;last=0;
            proposal=0;panel=0;left=0;right=0;
            w=x;a=active_b ? 255:x;b=active_b ? x:255;s=active_b ? 0:255;
            tick();rst=1;tick();
            if(x<27 && (!idle || code!==x[4:0]))$fatal(1,"boot");
            if(x>=27 && (!hold || idle || wr))$fatal(1,"invalid image");
        end
    endtask
    task reboot(input integer wanted);
        begin
            quiet();rst=0;#1;
            if(light!==0 || wr || idle || stopped)$fatal(1,"activity in reset");
            tick();rst=1;tick();
            if(!idle || code!==wanted[4:0])$fatal(1,"recovery got %d wanted %d",code,wanted);
        end
    endtask
    task settle;
        integer cycles;
        begin
            cycles=0;
            while(!idle && cycles<12)begin tick();cycles=cycles+1;end
            if(!idle || hold)$fatal(1,"no progress");
        end
    endtask
    task begin_change;
        begin
            boot(old,bank);
            case(kind)
                0:begin up=1;proposal=ids[goal/3];end
                1:begin issue=1;panel=ids[old/3];end
                2:begin ask_l=(who==1);ask_r=(who==2);left=ids[old/3];right=left;end
                3:stop=1;
            endcase
            tick();quiet();
            if(!wr || data!==goal[15:0] || (ATOMIC ? addr!=3:addr!=(1-bank)))
                $fatal(1,"staging mismatch");
        end
    endtask
    task reach_selector;
        begin
            tick();tick();
            if(!wr || addr!=2 || data!=(bank?255:0))$fatal(1,"selector not ready");
        end
    endtask
    task interrupt(input integer which,input integer value);
        integer expected;
        begin
            begin_change();
            expected=old;
            if(ATOMIC)begin
                w=value==0 ? old:goal;expected=w;
            end else if(which==0)begin
                if(addr==1)b=value;else a=value;
            end else begin
                reach_selector();s=value;
                if((s==0)!=bank)expected=goal;
            end
            reboot(expected);
            if(flashes)$fatal(1,"effect during cut");
            if(kind==2)begin
                // Both clients replay the same history. At most one may start.
                left=ids[old/3];right=left;ask_l=1;ask_r=1;
                repeat(10)tick();quiet();
                if(flashes!=(expected==old) || code!=goal || (flashes==1 && last!=1))
                    $fatal(1,"retry mismatch");
                reboot(goal);
                ask_r=1;repeat(9)tick();quiet();
                if(flashes!=(expected==old))$fatal(1,"replayed after second reboot");
            end else if(kind==3)begin
                repeat(9)tick();
                if(!stopped || code!=goal || flashes!=0)$fatal(1,"lost maintained stop");
            end
            ncuts=ncuts+1;
        end
    endtask

    initial begin
        if(LOCAL_SLOTS)for(i=0;i<10;i=i+1)ids[i]=i;
        else $readmemh("ids.mem",ids);
        nvec=0;ncuts=0;nsafe=0;nstop=0;normal=0;
        fd=$fopen("policy.txt","r");if(!fd)$fatal(1,"policy vectors");
        while(!$feof(fd))begin
            num=$fscanf(fd,"%d%d%d%d%d%d%d%d\n",old,st,child,person,lid,rid,goal,who);
            if(num!=8)$fatal(1,"policy format");
            boot(old,nvec%2);
            stop=st;up=child!=9;proposal=ids[child];issue=person!=9;panel=ids[person];
            ask_l=lid!=9;ask_r=rid!=9;left=ids[lid];right=ids[rid];
            tick();quiet();settle();
            if(flashes!= (who!=0) || last!=who || code!=goal || (st && !stopped))
                $fatal(1,"decision mismatch vector %0d",nvec);
            nvec=nvec+1;
        end
        $fclose(fd);
        fd=$fopen("change.txt","r");if(!fd)$fatal(1,"change vectors");
        while(!$feof(fd))begin
            num=$fscanf(fd,"%d%d%d%d\n",old,goal,who,kind);
            if(num!=4)$fatal(1,"change format");
            for(bank=0;bank<(ATOMIC?1:2);bank=bank+1)begin
                for(tear=0;tear<(ATOMIC?1:2);tear=tear+1)
                    for(raw=0;raw<(ATOMIC?2:256);raw=raw+1)interrupt(tear,raw);
                begin_change();done=0;repeat(3)tick();
                if(flashes!=0 || !wr)$fatal(1,"stalled write");
                done=1;settle();
                if(code!=goal || last!=who)$fatal(1,"completion");
                reboot(goal);
                if(last!=who)$fatal(1,"lost pulse evidence in monitor");
                normal=normal+1;
                // Cut between controller edges up to and including output.
                limit=ATOMIC ? 3:5;
                for(t=0;t<=limit;t=t+1)begin
                    begin_change();repeat(t)tick();
                    reboot(t<(ATOMIC?1:3)?old:goal);
                    if(flashes!=((who!=0)&&(t==limit)))$fatal(1,"phase cut %d",t);
                    nsafe=nsafe+1;
                end
                if(kind==2)for(t=0;t<limit;t=t+1)begin
                    begin_change();repeat(t)tick();stop=1;repeat(9)tick();
                    if(flashes || !stopped || code!=goal)$fatal(1,"cancel failed");
                    nstop=nstop+1;
                end
                // Corrupt the inactive/target payload before readback.
                begin_change();tick();
                if(ATOMIC)w=255;else if(bank==1)a=255;else b=255;
                tick();
                if(!hold||wr||flashes)$fatal(1,"readback fault");
            end
        end
        $fclose(fd);
        for(i=27;i<256;i=i+1)boot(i,i%2);
        if(ATOMIC)boot(16'h010d,0);
        // Unrecognized full IDs must not select the active AB entry.
        boot(13,0);ask_l=1;ask_r=1;left=LOCAL_SLOTS?9:0;right=LOCAL_SLOTS?15:ids[4]^256'd1;
        repeat(9)tick();
        if(flashes || code!=13)$fatal(1,"unrecognized input");
        if(ncuts!=(ATOMIC?120:61440) || nvec==0)$fatal(1,"coverage");
        $display("PASS ATOMIC=%0d LOCAL_SLOTS=%0d policy=%0d write_cuts=%0d boundary_cuts=%0d stops=%0d stalled_and_faulted=%0d",
                ATOMIC,LOCAL_SLOTS,nvec,ncuts,nsafe,nstop,normal);
        $finish;
    end
endmodule
