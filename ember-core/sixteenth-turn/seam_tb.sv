// Independent clocked cut fixture. Generated inputs are complete protected
// labels. The only exception is the explicit low-only comparison control.
module seam_tb;
    reg clk=0,reset_n=0,readable=1,end_now=0,done=1,valid=0,halted=0,trap=0;
    reg [1:0] command=0;
    reg [7:0] fence=0;
    reg [15:0] seat_nv,gen_nv;
    wire write_seat,write_gen,ready,live,credit,locked,exhausted,ask,show_card;
    wire [15:0] seat_data,gen_data,logical_word;
    wire [2:0] phase;
    wire [3:0] inner_phase;
    wire [36:0] source_label;
    reg [36:0] rx_label,old,current,latest;
    reg [8:0] piece,frame[0:12],quiet[0:1];
    reg drop_gen,drop_seat;
    reg [15:0] base;
    integer n,x,y,cut,port,mode,seam,hits,sw,gw,total=0,late=0,extra=0;
    integer stops=0,edits=0,g_wait,s_wait,actual;
    reg [15:0] saved_seat,saved_gen;
    integer seen;
    rolling_turn dut(.*);

    task tick;
        begin
            #1;
            if(write_gen && write_seat)$fatal(1,"overlapping NV writes");
            if(write_gen && done)begin
                if(live || gen_nv==65535 || gen_data!=gen_nv+1 || logical_word[4:0]!=30)
                    $fatal(1,"bad generation");
                if(!drop_gen)gen_nv<=gen_data;
                gw=gw+1;
            end
            if(write_seat && done)begin
                if(live || seat_data[0] || seat_data[15:5]!=seat_nv[15:5] ||
                   (gen_nv[0]?seat_data+2!=seat_nv:seat_data!=seat_nv+2))
                    $fatal(1,"seat");
                if(!drop_seat)seat_nv<=seat_data;
                sw=sw+1;
            end
            clk=1;#1;
            if(^{show_card,credit,live,locked,ready}===1'bx)$fatal(1,"unresolved signal");
            if(show_card)begin
                if(end_now||!reset_n||locked||!readable||credit||!sw)$fatal(1,"pulse");
                hits=hits+1;
            end
            if(credit && (!live || source_label[36:21]!=gen_nv ||
                source_label[3:0]!=logical_word[4:1] || source_label[3:0]==0))
                $fatal(1,"credit");
            clk=0;#1;
        end
    endtask
    task neutral;
        begin command=0;valid=0;halted=0;trap=0;piece=0;end_now=0;rx_label=0;end
    endtask
    task init(input [15:0] e,input [15:0] q,input [7:0] reader);
        begin
            neutral();reset_n=0;fence=reader;gen_nv=e;seat_nv=q;
            hits=0;sw=0;gw=0;done=1;readable=1;drop_gen=0;drop_seat=0;
            old={e,reader,13'ha21};current=0;
            tick();reset_n=1;repeat(3)tick();if(!ready)$fatal(1,"setup");
        end
    endtask
    task arm(input integer funded);
        integer i;
        begin
            if(!ready)$fatal(1,"not ready %d",phase);
            command=funded?2:1;tick();command=0;
            for(i=0;i<12 && !live;i=i+1)tick();
            if(!live || credit!=funded)$fatal(1,"launch");
            latest=source_label;
        end
    endtask
    task send_frame(input [36:0] tag,input integer kind);
        integer i;
        begin
            rx_label=tag;valid=1;
            for(i=0;i<(kind?13:2);i=i+1)begin piece=kind?frame[i]:quiet[i];tick();end
            valid=0;halted=1;tick();neutral();repeat(8)tick();
        end
    endtask
    task act(input integer event_id,input integer kind);
        begin
            command=event_id==1?2:0;
            rx_label=event_id<22?old:current;
            valid=(event_id>=8 && event_id<=20) ||
                  (event_id>=22 && event_id<=(kind?34:23));
            halted=(event_id==21 || event_id==35);
            if(valid && event_id<22)piece=frame[event_id-8];
            else if(valid)piece=kind?frame[event_id-22]:quiet[event_id-22];
            tick();
            if(event_id==7)current=source_label;
            command=0;valid=0;halted=0;piece=0;
        end
    endtask
    task scheduled(input integer j);
        begin
            done=1;actual=j;
            if(j>1 && j<=1+g_wait)begin done=0;actual=1;end
            else if(j>1+g_wait)begin
                actual=j-g_wait;
                if(actual>4 && actual<=4+s_wait)begin done=0;actual=4;end
                else if(actual>4+s_wait)actual=actual-s_wait;
            end
            act(actual,mode);
        end
    endtask

    initial begin
        $readmemh("ask.mem",frame);$readmemh("quiet.mem",quiet);
        // Genuine old label, recorded at the earlier live G1. Reserve all
        // fifteen using quiet turns. Replay the physical low-tag mistake once.
        for(x=0;x<=1;x=x+1)begin
            init(0,16'h1420,0);
            for(n=1;n<=15;n=n+1)begin
                arm(1);if(n==1)old=latest;send_frame(latest,0);
                if(hits || !ready || sw!=n || gw)$fatal(1,"prior row");
            end
            arm(1);current=latest;
            if(old[20:0]!=current[20:0] || old[36:21]!=0 || current[36:21]!=1)
                $fatal(1,"negative control setup");
            // Unsafe control reconstructs the missing high bits on arrival.
            send_frame(x?{gen_nv,old[20:0]}:old,1);
            if(hits!=x || credit==x)$fatal(1,"discrimination");
            seen=hits;send_frame(current,1);send_frame(current,1);
            if(hits!=1 || !ready)$fatal(1,"delivery");
            $display("CONTROL %0d %0d %0d %0d %0d",x,old,current,seen,hits-seen);
        end

        // Both directions, carry across high bit, and final legal rotation.
        for(seam=0;seam<4;seam=seam+1)begin
            case(seam)
                0:base=0;1:base=1;2:base=16'h7fff;default:base=16'hfffe;
            endcase
            for(port=0;port<=1;port=port+1)
            for(mode=0;mode<=1;mode=mode+1)
            for(g_wait=0;g_wait<=2;g_wait=g_wait+2)
            for(s_wait=0;s_wait<=3;s_wait=s_wait+3)
            for(cut=0;cut<=42+g_wait+s_wait;cut=cut+1)begin
                init(base,base[0]?16'h1420:16'h143e,port*2);
                for(n=1;n<=cut;n=n+1)scheduled(n);
                if(locked || gw!=(cut>=2+g_wait) || sw!=(cut>=5+g_wait+s_wait) ||
                   hits!=(mode && cut>=38+g_wait+s_wait))$fatal(1,"history %d",cut);
                if(cut>=7+g_wait+s_wait && cut<=34+g_wait+s_wait && !credit)
                    $fatal(1,"stale took credit");
                if(cut<7+g_wait+s_wait && (credit || live))$fatal(1,"premature");
                saved_seat=seat_nv;saved_gen=gen_nv;seen=hits;
                if(port==0 && !g_wait && !s_wait)
                    $display("SNAP %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",seam,mode,cut,
                             gen_nv,seat_nv,logical_word,credit,hits,gw,sw);
                neutral();command=2;reset_n=0;done=1;tick();reset_n=1;repeat(6)tick();
                if(ready||hits!=seen||write_gen||write_seat||credit||live||
                    seat_nv!=saved_seat||gen_nv!=saved_gen)$fatal(1,"held approval");
                command=0;repeat(3)tick();
                send_frame(old,1);arm(0);send_frame(latest,1);
                if(hits!=seen || gen_nv!=saved_gen || seat_nv!=saved_seat)$fatal(1,"restored");
                // No repeated generation advance when power was lost midway.
                arm(1);
                if(gen_nv!=base+1 || gw!=1 || latest[3:0]!=(cut>=5+g_wait+s_wait?2:1))
                    $fatal(1,"resumption");
                send_frame(old,1);
                if(hits!=seen || !credit)$fatal(1,"old crossed");late=late+1;
                if(current!=0)begin
                    if(current==latest)$fatal(1,"issued twice");
                    send_frame(current,1);
                    if(hits!=seen || !credit)$fatal(1,"pre-cut");extra=extra+1;
                end
                send_frame(latest,1);send_frame(latest,1);
                if(hits!=seen+1 || !ready || gw!=1 || sw!=(cut>=5+g_wait+s_wait?2:1))
                    $fatal(1,"fresh or duplicate");
                if(port==0 && !g_wait && !s_wait)
                    $display("BOOT %0d %0d %0d %0d %0d %0d",seam,mode,cut,latest[3:0],hits-seen,gw);
                total=total+1;
            end
        end
        // Stop wins through the display edge, including both storage writes.
        for(x=1;x<=38;x=x+1)begin
            init(0,16'h143e,0);
            for(n=1;n<=42;n=n+1)begin end_now=n==x;act(n,1);end
            if(hits || credit || !ready)$fatal(1,"stop %d",x);
            stops=stops+1;
        end
        // Corrupt the high label of one event in an otherwise good frame.
        for(x=21;x<=36;x=x+1)for(y=0;y<14;y=y+1)begin
            init(0,16'h143e,0);arm(1);
            for(n=0;n<14;n=n+1)begin
                rx_label=latest^((n==y)?(37'd1<<x):0);
                valid=n<13;halted=n==13;if(valid)piece=frame[n];tick();
            end
            neutral();repeat(8)tick();if(hits)$fatal(1,"changed generation event");
            edits=edits+1;
        end
        for(x=0;x<2;x=x+1)begin
            init(0,16'h143e,0);drop_gen=x==0;drop_seat=x==1;
            command=2;tick();command=0;repeat(10)tick();
            if(!locked||credit||hits||live)$fatal(1,"missing readback");
        end
        init(0,16'h143e,0);arm(1);fence=2;tick();
        if(!locked||live||credit)$fatal(1,"stale reader");
        init(0,16'h143e,0);arm(1);gen_nv=3;tick();
        if(!locked||live||credit)$fatal(1,"epoch moved");
        if(total!=2912 || extra!=2304 || late!=total || edits!=224 || stops!=38)
            $fatal(1,"coverage %d %d",total,extra);
        $display("PASS %0d %0d %0d %0d %0d",total,late,extra,stops,edits);
        $finish;
    end
endmodule
