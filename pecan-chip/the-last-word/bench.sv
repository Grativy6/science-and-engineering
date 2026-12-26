module plan_tb;
    reg [7:0] fence;
    reg [63:0] a=64'h1441282314211422,b=64'h1441282314211422;
    reg [2:0] cmd=0,seat_op=0;
    reg port_id,panel_ok=0,mail_ok=1,verified=1,readable=1,quiescent=1,lamp=0;
    reg [1:0] seat=1,slot=0;
    reg [6:0] generation;
    reg [12:0] tag=13'ha21;
    wire accept,spend;
    wire [1:0] dest,enabled;
    wire [15:0] payload;
    integer i,j,k,r,count;
    dock_plan dut(.*);
    initial begin
        count=0;
        for(i=0;i<256;i=i+1)for(j=0;j<128;j=j+1)for(k=0;k<2;k=k+1)begin
            fence=i;generation=j;port_id=k;#1;
            if(accept!==(i==j*2 && k==j%2)||spend!==accept||enabled===3)
                $fatal(1,"ownership");
            if(accept&&(payload!==16'h1422||dest!==k[1:0]))$fatal(1,"wrong target");
            count=count+1;
        end
        panel_ok=1;mail_ok=0;
        for(i=0;i<127;i=i+1)begin
            generation=i;fence=i*2;cmd=1;quiescent=0;#1;
            if(accept)$fatal(1,"busy transfer");
            quiescent=1;#1;if(!accept||payload!=2*i+1)$fatal(1,"freeze");
            fence=i*2+1;cmd=3;verified=0;#1;if(accept)$fatal(1,"directory");
            verified=1;readable=0;#1;if(accept)$fatal(1,"lost source");
            readable=1;
            for(r=0;r<64;r=r+1)begin
                b=a^(64'd1<<r);#1;if(accept)$fatal(1,"image");
            end
            b=a;#1;if(!accept||payload!=2*i+2||dest!=2)$fatal(1,"publish");
        end
        generation=127;cmd=1;fence=254;#1;if(accept)$fatal(1,"wrap");
        fence=255;cmd=3;#1;if(accept)$fatal(1,"fault");
        $display("PASS %0d generation/port combinations, 8128 unequal images and 127 publication transitions",count);
        $finish;
    end
endmodule

module dock_tb;
    localparam [63:0] HOME=64'h1441282314211422;
    reg clk=0,reset_n=1,inhibit=0;
    reg [7:0] fence;
    reg [63:0] a,b;
    reg [2:0] cmd,seat_op;
    reg port_id,panel_ok,mail_ok,verified,readable,quiescent,lamp,done;
    reg [1:0] seat,slot;
    reg [6:0] generation;
    reg [12:0] tag;
    wire idle,wr,hold;
    wire [1:0] live,destination,word_index,light;
    wire [15:0] wdata;
    integer i,g,cut,mode,hits,before_count,steps,total;
    reg [7:0] wanted;
    reg [63:0] source,blank;
    dock_owner dut(.*);
    task tick;
        begin
            #1;if(wr && done)case(destination)
                0:a[16*word_index+:16]<=wdata;
                1:b[16*word_index+:16]<=wdata;
                2:fence<=wdata[7:0];
                default:$fatal(1,"destination");
            endcase
            clk=1;#1;
            if(light!==0)begin
                if(!reset_n||inhibit||fence[0]||light!=1||hits!=0)$fatal(1,"extra light");
                hits=hits+1;
            end
            if(live==3)$fatal(1,"both readers");
            clk=0;#1;
        end
    endtask
    task quiet;
        begin
            panel_ok=0;mail_ok=0;port_id=0;cmd=0;generation=0;tag=13'ha21;
            done=1;slot=0;seat_op=0;lamp=0;seat=1;
        end
    endtask
    task reboot;
        begin
            quiet();reset_n=0;tick();if(wr||light||live)$fatal(1,"dark");
            reset_n=1;tick();if(!idle)$fatal(1,"boot");
        end
    endtask
    task init(input integer gen);
        begin
            hits=0;inhibit=0;verified=1;readable=1;quiescent=1;
            fence=2*gen;a=gen%2?0:HOME;b=gen%2?HOME:0;reboot();
        end
    endtask
    task admin(input integer gen,input integer action,input integer ix);
        begin
            quiet();panel_ok=1;cmd=action;generation=gen;seat=ix;tick();
            quiet();repeat(3)tick();if(!idle)$fatal(1,"stalled");
        end
    endtask
    task ask(input integer gen,input integer which,input integer expect_start);
        begin
            before_count=hits;quiet();mail_ok=1;generation=gen;port_id=which;tick();
            quiet();repeat(5)tick();
            if(hits-before_count!=expect_start)$fatal(1,"late mail %d %d",gen,which);
        end
    endtask
    task phase(input integer ix,input integer gen);
        begin
            quiet();panel_ok=1;generation=gen;
            if(ix==0)cmd=1;else if(ix==5)cmd=3;
            else begin cmd=2;seat=ix-1;end
            tick();quiet();
            if(!wr)$fatal(1,"not admitted %d",ix);
        end
    endtask
    initial begin
        total=0;
        for(g=0;g<127;g=g+1)for(cut=0;cut<6;cut=cut+1)for(mode=0;mode<3;mode=mode+1)begin
            init(g);
            for(i=0;i<6;i=i+1)begin
                phase(i,g);
                if(i==cut)begin
                    // old before completion, new before readback, new after verification
                    done=0;mail_ok=1;port_id=g%2;generation=g;repeat(2)tick();quiet();
                    repeat(mode)tick();reboot();
                    if(mode==0)phase(i,g);
                end
                repeat(3)tick();
                if(i<5 && live!=0)$fatal(1,"early enable");
                if(i<5)begin ask(g,g%2,0);ask(g+1,1-g%2,0);end
            end
            if(fence!==2*g+2||a!==HOME||b!==HOME)$fatal(1,"household changed");
            ask(g,g%2,0);ask(g,1-g%2,0);ask(g+1,g%2,0);
            ask(g+1,1-g%2,1);reboot();ask(g+1,1-g%2,0);
            total=total+1;
        end
        if(total!=2286)$fatal(1,"coverage");
        // Spend immediately before freezing. Do not resurrect the pre-spend snapshot.
        for(cut=0;cut<=4;cut=cut+1)begin
            init(0);mail_ok=1;tick();quiet();
            repeat(cut)tick();reboot();
            admin(0,1,0);for(i=0;i<4;i=i+1)admin(0,2,i);
            admin(0,3,0);ask(1,1,cut==0);ask(0,0,0);
            if(hits!=(cut==0||cut>=3))$fatal(1,"spend cut %d",cut);
        end
        init(0);admin(0,1,0);admin(0,2,1);readable=0;
        admin(0,3,0);if(live!=0)$fatal(1,"unsafe loss");
        for(i=0;i<4;i=i+1)admin(0,4,i);
        admin(0,5,0);readable=1;
        if(live!=2||b!=0)$fatal(1,"recovery");
        ask(0,0,0);ask(1,1,0);
        init(0);
        for(g=0;g<2;g=g+1)begin
            admin(g,1,0);for(i=0;i<4;i=i+1)admin(g,2,i);admin(g,3,0);
        end
        ask(0,0,0);ask(2,0,1);ask(2,0,0);
        $display("PASS %0d handoff cut schedules, five spend boundaries, cold reset and A-B-A",total);
        $finish;
    end
endmodule
