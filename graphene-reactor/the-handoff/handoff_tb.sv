// Nonvolatile bytes belong to the fixture. Each accepted memory operation
// takes one edge unless explicitly stalled. All interruption points are local.
module tests;
    reg clk=0,rst=0,done=0,fv=0,sv=0,ft=0,st=0,gap=0,ack=0;
    reg [7:0] A,B,S;
    reg [21:0] first;
    reg [22:0] second;
    reg [5:0] reply;
    wire wr,take_i,take_j,stable,waiting,attempt,offer,hold;
    wire [7:0] data;
    wire [1:0] addr;
    wire [4:0] slot;
    wire [2:0] last;
    wire [5:0] frame;
    handoff dut(clk,rst,A,B,S,wr,addr,data,done,fv,first,ft,sv,second,st,gap,
                take_i,take_j,stable,waiting,attempt,slot,last,offer,frame,ack,reply,hold);
    integer n,file,nread,old,kind,word,goal,bank,mode,elapsed,writes,progress,tears;
    integer mins[0:2], maxs[0:2];
    wire [7:0] image=(S==0)?B:A;

    task pulse;
      begin
        #1;clk=1;
        if(wr && done) begin
            writes=writes+1;
            case(addr)
                0:A<=data;
                1:B<=data;
                2:S<=data;
                default:$fatal(1,"bad address");
            endcase
        end
        #1;clk=0;#1;
      end
    endtask
    task check_image(input integer want);
      begin
        if(!stable || hold || wr || image!==want[7:0] || last!==want/44 ||
           attempt!==((want/22)%2) || slot!==want%22 || waiting!==(want%22!=0) ||
           offer!==((want%22==0)&&(want/44!=0))) $fatal(1,"boot %0d %0d %0d",want,image,dut.state);
        if(offer && (frame[5:2]!==9 || frame[1:0]!==((want/44)-1))) $fatal(1,"bad receipt");
      end
    endtask
    task power(input integer want);
      begin
        rst=0;#1;
        if(wr || take_i || take_j || offer || stable) $fatal(1,"live at cut");
        fv=0;sv=0;ack=0;done=0;
        pulse();rst=1;pulse();check_image(want);
      end
    endtask
    task ack_if_needed;
      begin
        if(offer) begin
            reply=frame ^ 6'h08;ack=1;pulse();
            if(!offer) $fatal(1,"wrong source ack");
            reply=frame;pulse();ack=0;
            if(offer || !stable) $fatal(1,"matching ack ignored");
        end
      end
    endtask
    task trial(input integer m);
      integer before_switch, guard;
      begin : body
        rst=0;#1;
        A=bank ? 8'hcf : old; B=bank ? old : 8'h26; S=bank ? 0 : 8'haf;
        power(old);ack_if_needed();
        first=word;second=word;gap=(kind==2);fv=kind==0;sv=!fv;
        ft=attempt;st=!attempt;#1;
        if(take_i||take_j) $fatal(1,"stale attempt accepted");
        pulse();ft=!attempt;st=attempt;#1;
        if((kind==0 && !take_i) || (kind!=0 && !take_j)) $fatal(1,"offer lost");
        pulse();fv=0;sv=0;first=~first;second=~second;
        writes=0;elapsed=0;
        if(m==1) begin power(old); disable body; end
        while(!wr && elapsed<24) begin
            if(stable||offer) $fatal(1,"early output");
            pulse();elapsed=elapsed+1;
        end
        if(!wr || addr!==1-bank || data!==goal[7:0]) $fatal(1,"wrong draft %0d %0d %0d %0d",n,old,data,goal);
        if(m==2) begin
            if(bank) A=8'h0a;else B=8'h0a;
            power(old);disable body;
        end
        if(m==3) begin
            done=1;pulse();done=0;power(old);disable body;
        end
        if(m==4) begin
            done=1;pulse();done=0;
            if(bank) A=goal^1;else B=goal^1;
            pulse();if(!hold||wr||offer) $fatal(1,"bad data published");
            power(old);disable body;
        end
        if(m==5) begin
            repeat(2) pulse();
            if (!wr || addr!==1-bank || image!==old) $fatal(1,"unstable request");
        end
        done=1;pulse();done=0;elapsed=elapsed+1;
        if(wr||image!==old) $fatal(1,"staged image visible");
        pulse();elapsed=elapsed+1;
        if(!wr || addr!=2 || data!==(bank?8'hff:8'h00)) $fatal(1,"marker wrong");
        if(m>=6 && m<=8) begin
            S=m==6?0:m==7?8'hff:8'ha7;
            before_switch=(S==0);
            power(before_switch==bank?old:goal);
            tears=tears+1;disable body;
        end
        done=1;pulse();done=0;elapsed=elapsed+1;
        if(m==9) begin power(goal);disable body; end
        if(m==10) begin
            S=bank?0:8'hff;pulse();
            if(!hold||wr||offer) $fatal(1,"selector readback missed");
            power(old);disable body;
        end
        pulse();elapsed=elapsed+1;
        check_image(goal);
        if(writes!=2) $fatal(1,"write count");
        if(m==0) begin
            if(elapsed<mins[kind]) mins[kind]=elapsed;
            if(elapsed>maxs[kind]) maxs[kind]=elapsed;
        end
        if(offer) begin
            repeat(2) pulse();
            if(!offer) $fatal(1,"dropped before acknowledgment");
        end
        power(goal);ack_if_needed();progress=progress+1;
      end
    endtask

    initial begin
        n=0;tears=0;progress=0;
        for(mode=0;mode<3;mode=mode+1) begin mins[mode]=100;maxs[mode]=0;end
        file=$fopen("jobs.txt","r");if(!file)$fatal(1,"jobs missing");
        while(!$feof(file)) begin
            nread=$fscanf(file,"%d %d %d %d\n",old,kind,word,goal);
            if(nread!=4) $fatal(1,"parse");
            for(bank=0;bank<=1;bank=bank+1)
                for(mode=0;mode<=10;mode=mode+1) trial(mode);
            n=n+1;
        end
        $fclose(file);
        for(mode=220;mode<=255;mode=mode+1) begin
            rst=0;A=mode;S=255;#1;rst=1;pulse();
            if (!hold||wr||offer||stable) $fatal(1,"bad image accepted");
        end
        if(n<830 || progress!=4*n || tears!=6*n) $fatal(1,"coverage");
        $display("PASS %0d vectors x 2 banks x 11 schedules; %0d selector cuts, 36 invalid images",n,tears);
        $display("Clocks after acceptance to stable, zero stalls: first %0d..%0d, second %0d..%0d, gap %0d..%0d",mins[0],maxs[0],mins[1],maxs[1],mins[2],maxs[2]);
        $finish;
    end
endmodule
