module rule_tb;
    reg [15:0] word_q;
    reg [1:0] seat,install;
    reg lamp,qualified,paused;
    reg [2:0] operation;
    reg [12:0] verified_tag;
    wire valid,spending;
    wire [15:0] next_word;
    integer fd,n,w,s,l,o,i,q,h,t,y,a,v,count;
    seat_rule dut(.*);
    initial begin
        fd=$fopen("oracle.txt","r");if(!fd)$fatal(1,"oracle");
        count=0;
        while(!$feof(fd))begin
            n=$fscanf(fd,"%d%d%d%d%d%d%d%d%d%d%d\n",w,s,l,o,i,q,h,t,y,a,v);
            if(n!=11)$fatal(1,"format");
            word_q=w;seat=s;lamp=l;operation=o;install=i;
            qualified=q;paused=h;verified_tag=t;#1;
            if(next_word!==y[15:0]||spending!==a[0]||valid!==v[0])
                $fatal(1,"row %d word %h tag %h op %d got %h want %h",count,w,t,o,next_word,y);
            count=count+1;
        end
        if(count<700000)$fatal(1,"population");
        $display("PASS %0d RTL rule comparisons",count);
        $finish;
    end
endmodule

module bridge_tb;
    reg clk=0,reset_n=1,open_ok=0,sample=0,level=0;
    reg [12:0] challenge;
    wire emit_request;
    wire [12:0] tag;
    integer k,n,j,mask,seen,lows,count;
    request_edge dut(.*);
    task tick;
        begin #1;clk=1;#1;clk=0;#1;end
    endtask
    initial begin
        count=0;
        for(n=0;n<=8;n=n+1)for(mask=0;mask<(1<<n);mask=mask+1)begin
            reset_n=0;tick();reset_n=1;
            sample=1;level=0;open_ok=1;challenge=13'hA21;tick();
            // G1 low cannot authorize a G2 high. Re-offer G2 every cycle.
            challenge=13'hA22;sample=0;tick();sample=1;
            seen=0;lows=0;
            for(j=0;j<n;j=j+1)begin
                level=mask[j];tick();
                if(tag!=challenge || emit_request!==(level && lows!=0 && seen==0))
                    $fatal(1,"freshness");
                if(!level)lows=1;
                if(emit_request)seen=1;
            end
            count=count+1;
        end
        $display("PASS %0d hardware source traces",count);
        $finish;
    end
endmodule

module owner_tb;
    reg clk=0,reset_n=1,paused=0,panel_ok=0,panel_lamp=0,mail_ok=0,requested_lamp=0;
    reg [2:0] panel_op=0;
    reg [1:0] panel_addr=1,install=1,destination=1;
    reg [12:0] verified_tag=0;
    wire idle,hold,pause_ack;
    wire [1:0] start;
    integer i,hits=0,last=0;
    single_owner dut(.*);
    task tick;
        begin
            #1;clk=1;#1;
            if(hold||start===3||((paused||!reset_n)&&start!=0))$fatal(1,"bad output");
            if(start!=0)begin hits=hits+1;last=start;end
            clk=0;#1;
        end
    endtask
    task reboot;
        begin reset_n=0;tick();reset_n=1;tick();end
    endtask
    task admin(input integer op,input integer s,input integer lamp,input integer m);
        begin
            panel_addr=s;panel_lamp=lamp;panel_op=op;install=m;panel_ok=1;
            tick();panel_ok=0;repeat(5)tick();
            if(!idle)$fatal(1,"operation held");
        end
    endtask
    task send_mail(input [12:0] token,input integer addr,input integer color,input integer expect_start);
        integer old;
        begin
            old=hits;destination=addr;requested_lamp=color;mail_ok=1;verified_tag=token;
            tick();mail_ok=0;repeat(5)tick();
            if(!idle || hits!=old+expect_start || (expect_start && last!=(1<<color)))
                $fatal(1,"delivery tag=%h addr=%d lamp=%d",token,addr,color);
        end
    endtask
    initial begin
        reboot();
        for(i=0;i<4;i=i+1)begin
            admin(3,i,0,1);admin(1,i,0,0);admin(1,i,1,0);
            if(dut.storage.words[i]!=16'h1421)$fatal(1,"initial");
        end
        admin(1,1,0,0);reboot();
        send_mail(13'ha21,1,0,0); // stale River amber G1
        send_mail(13'ha22,0,0,0); // wrong destination
        send_mail(13'ha22,1,1,0); // wrong lamp
        send_mail(13'ha22,1,0,1);reboot();
        send_mail(13'ha22,1,0,0);
        send_mail(13'ha31,1,1,1); // independent blue G1
        admin(4,1,0,0);send_mail(13'ha22,1,0,0);
        admin(3,1,0,2);admin(1,1,0,0);reboot();
        send_mail(13'ha21,1,0,0);
        send_mail(13'hc41,1,0,1); // spare B2
        admin(3,1,0,1);admin(1,1,0,0);
        send_mail(13'ha21,1,0,0);
        send_mail(13'ha61,1,0,1); // original chip back as B3
        for(i=0;i<4;i=i+1)
            if(i!=1 && dut.storage.words[i]!=16'h1421)$fatal(1,"neighbor changed");
        if(hits!=4)$fatal(1,"wrong count");
        $display("PASS four seat reader: renewal, wrong address, lamp, reboot, removal, spare and original reinserted");
        $finish;
    end
endmodule
