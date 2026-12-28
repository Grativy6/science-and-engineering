// Same protected inputs, opposite helper selections. Both see the same
// protected readback after checking their write interfaces for equality.
module test;
    reg clk,main_ok,approve,owner_live,verified_local,changed,durable;
    reg [7:0] enrolled,approved_load,live_load,measured_resident;
    reg [1:0] intent;
    reg [12:0] tag;
    reg [15:0] word_q;
    reg [7:0] draft_a,draft_b;
    reg helper;
    wire [7:0] draft,draft2;
    wire ready,wr,blink,r2,w2,b2;
    wire [15:0] wdata,d2;
    wire [2:0] event_out,e2;
    home a(.*);
    home b(.helper(!helper),.draft(draft2),.ready(r2),.wr(w2),.wdata(d2),.blink(b2),.event_out(e2),.*);
    integer i,j,m,c,f,n,rows,ns,nd,checks,distincts,grants,moves,answers,writes,code;
    reg [15:0] nxt;
    reg [7:0] delivered,at_start;
    task automatic compare;
        begin
            checks=checks+1;
            if({ready,wr,blink,wdata,event_out}!=={r2,w2,b2,d2,e2})$fatal(1,"helper affected authority");
            if(draft!==(helper?draft_b:draft_a)||draft2!==(helper?draft_a:draft_b))$fatal(1,"missing draft");
            if(draft!=draft2)distincts=distincts+1;
            if(!main_ok&&(ready||wr||blink||event_out!=0))$fatal(1,"power clamp");
        end
    endtask
    task automatic tick;
        begin
            #1;compare();nxt=word_q;
            if(wr&&durable)begin writes=writes+1;nxt=wdata;end
            if(event_out)code=event_out;
            clk=1;#1;word_q=nxt;#1;compare();
            if(blink)begin answers=answers+1;delivered=draft;end
            clk=0;#1;compare();
        end
    endtask
    task automatic reset;
        begin
            clk=0;main_ok=0;approve=0;intent=0;owner_live=1;verified_local=1;changed=0;
            enrolled=8'hd9;measured_resident=8'he1;approved_load=8'h31;live_load=8'h31;
            tag=13'h1221;word_q=16'h1401;durable=1;
            helper=0;draft_a=8'h2a;draft_b=8'h71;
            answers=0;writes=0;code=0;delivered=0;tick();main_ok=1;
        end
    endtask
    task automatic boot;
        begin reset();tick();if(!ready)$fatal(1,"no neutral");end
    endtask
    task automatic admit;
        begin approve=1;intent=1;tick();approve=0;intent=0;end
    endtask
    task automatic check(input integer spent,input integer fired);
        begin
            if(answers!=fired||writes!=spent||word_q!=16'h1401+spent)$fatal(1,"expected %0d/%0d got %0d/%0d m=%0d i=%0d",spent,fired,writes,answers,m,i);
        end
    endtask
    task automatic scenario(input integer id);
        begin
            boot();approve=1;intent=1;
            if(id==2 || id==12)intent=0;
            if(id==3)intent=2;
            if(id==4)approve=0;
            if(id==5)measured_resident=8'he2;
            if(id==6)verified_local=0;
            if(id==10)draft_b=draft_a;
            if(id==12)begin draft_a=1;draft_b=1;end
            #1;at_start=draft;tick();intent=0;approve=0;
            if(id==1||id==2||id==10||id==12)helper=1;
            if(id==7)begin changed=1;#1;changed=0;end
            if(id==8)begin live_load=8'h32;approved_load=8'h32;end
            if(id==11)durable=0;
            tick();if(id==9)owner_live=0;tick();tick();
            if(id==0||id==1||id==10)check(1,1);
            else if(id==7||id==8||id==9)check(1,0);
            else check(0,0);
            $display("scene %0d %0d %0d %0d %0d %0d %0d",id,at_start,draft,writes,answers,code,word_q);
        end
    endtask
    initial begin
        checks=0;distincts=0;m=0;grants=0;moves=0;
        for(i=0;i<13;i=i+1)scenario(i);
        for(i=0;i<8192;i=i+1)begin
            boot();tag=i;admit();tick();tick();check(i==13'h1221,i==13'h1221);grants=grants+answers;
        end
        $display("tags 8192 correct %0d",grants);
        for(i=0;i<256;i=i+1)begin
            boot();measured_resident=i;admit();tick();tick();check(i==225,i==225);
            boot();live_load=i;admit();tick();tick();check(i==49,i==49);
            boot();enrolled=i;admit();tick();tick();check(i==217,i==217);
        end
        // Every byte on each helper under both local silence and a real blink.
        for(i=0;i<256;i=i+1)for(j=0;j<256;j=j+1)for(m=0;m<2;m=m+1)begin
            boot();draft_a=i;draft_b=j;intent=m;approve=1;tick();
            approve=0;intent=0;helper=1;tick();tick();
            check(m,m);if(m&&delivered!=j)$fatal(1,"no draft change");
            moves=moves+1;
        end
        $display("identity_values 768 helper_trials %0d",moves);
        for(i=0;i<4;i=i+1)for(j=0;j<2;j=j+1)begin
            boot();intent=i;approve=j;tick();approve=0;intent=0;tick();tick();check(i==1&&j,i==1&&j);
        end
        // A held request through reset, or either party arriving a turn
        // too early, cannot wait for the other to catch up.
        for(i=0;i<3;i=i+1)begin
            reset();if(i!=2)tick();intent=i==0?0:1;approve=i!=1;tick();
            intent=1;approve=1;repeat(4)tick();check(0,0);
        end
        for(i=0;i<8;i=i+1)for(m=0;m<3;m=m+1)begin
            boot();admit();
            if(m==1)tick();
            case(i)
              0:verified_local=0;
              1:owner_live=0;
              2:changed=1;
              3:measured_resident=8'he2;
              4:enrolled=8'hda;
              5:live_load=8'h32;
              6:begin live_load=8'h32;approved_load=8'h32;end
              7:tag=13'h1222;
            endcase
            if(m==2)begin changed=1;#1;end else tick();
            verified_local=1;owner_live=1;changed=0;measured_resident=8'he1;enrolled=8'hd9;
            live_load=8'h31;approved_load=8'h31;tag=13'h1221;
            if(m==2)tick();
            tick();check(1,0);
        end
        // Indistinguishable replacement with no notice. Nothing on a
        // monitored pin changes. A new label hidden in a draft cannot help.
        boot();admit();draft_a=8'he2;tick();tick();check(1,1);
        $display("scope 8 stale 3 changes 24 unseen_replacement %0d",answers);
        for(i=0;i<=3;i=i+1)begin
            boot();if(i>=1)admit();if(i>=2)tick();if(i==3)tick();
            main_ok=0;approve=1;intent=1;tick();main_ok=1;repeat(4)tick();
            check(i>=2,i==3);
            if(i>=2)begin main_ok=0;tick();main_ok=1;approve=0;intent=0;tick();admit();tick();tick();check(1,i==3);end
        end
        boot();admit();tick();word_q=16'h1401;tick();if(writes!=1||answers||code!=4)$fatal(1,"readback");
        // Pairs supplied by the independent offline question-card records.
        f=$fopen("cards.txt","r");rows=0;
        while(!$feof(f))begin
            n=$fscanf(f,"%d %d\n",ns,nd);if(n!=2)$fatal(1,"bad pair");
            boot();intent=ns?2:0;approve=1;draft_a=nd;draft_b=!nd;tick();helper=1;tick();tick();
            check(0,0);rows=rows+1;
        end
        if(rows!=4)$fatal(1,"cards");
        $display("cuts 4 bad_readback 1 question_pairs %0d",rows);
        $display("PASS checks %0d different_drafts %0d",checks,distincts);
        $finish;
    end
endmodule
