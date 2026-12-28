// Identical inputs to a protected gate with the recorder powered vs absent.
// The shared word is a single trusted atomic test fixture. Never a host input.
module test;
    reg clk,main_ok,approve,owner_live,verified_local,changed,durable,hold_ok;
    reg [7:0] enrolled,approved_load,live_load;
    reg [12:0] tag;
    reg [15:0] word_q;
    wire ready,wr,blink,cs_n,sck,mosi,done;
    wire [15:0] wdata;
    wire [2:0] event_out;
    wire r2,w2,b2,off_cs,off_sck,off_mosi,off_done,other_ready,other_wr,other_blink;
    wire [2:0] e2,other_event;wire [15:0] data2,other_data;
    last_pulse active(.*);
    last_pulse absent(.hold_ok(1'b0),.ready(r2),.wr(w2),.blink(b2),.wdata(data2),.event_out(e2),
        .cs_n(off_cs),.sck(off_sck),.mosi(off_mosi),.done(off_done),.*);
    pin_gate #(.FUSE(8'hda)) other(.ready(other_ready),.wr(other_wr),.blink(other_blink),
        .wdata(other_data),.event_out(other_event),.*);
    integer i,j,mode,legal,checks,answers,swaps,cut,cut_tests,trace,edge_index,expect_label;
    integer writes,starts,other_starts,pulses;
    reg [2:0] cause;
    reg [7:0] saved;
    reg [39:0] payload;
    reg [15:0] update;
    reg prior_sck;
    wire [3:0] recovered;
    wire receipt_valid,conflict;
    // Use Why It Closed's local decoder for the previously empty A cell.
    // The reader here is an observation fixture with W already retired.
    receipt view(.clk(clk),.up(1'b1),.cancel_event(1'b0),.end_event(1'b0),.launched(1'b0),
        .take(1'b0),.w(8'h00),.a(saved),.raw_cmd(3'b0),.raw_a(),.target(),.cmd(),
        .reason(recovered),.present(receipt_valid),.malformed(conflict));
    task automatic compare;
        begin
            checks=checks+1;
            if({r2,w2,b2,data2,e2}!=={ready,wr,blink,wdata,event_out})$fatal(1,"authority depends on reserve");
            if(!main_ok && (wr||blink||ready||event_out))$fatal(1,"power clamp");
            if(off_done||!off_cs||off_sck)$fatal(1,"off path");
        end
    endtask
    task automatic cycle;
        begin
            #1;compare();
            if(wr&&durable)begin update=wdata;writes=writes+1;end else update=word_q;
            if(event_out)cause=event_out;
            prior_sck=sck;clk=1;#1;
            // Previous data at a rise, steady through the sampled high time.
            if(sck&&!prior_sck)begin
                if(cs_n)$fatal(1,"clock without select");
                pulses=pulses+1;payload={payload[38:0],mosi};
            end
            word_q=update;#1;compare();
            if(blink)starts=starts+1;
            if(other_blink)other_starts=other_starts+1;
            clk=0;#1;compare();
        end
    endtask
    task automatic boot;
        begin
            clk=0;main_ok=0;approve=0;owner_live=1;verified_local=1;changed=0;
            durable=1;hold_ok=0;enrolled=8'hd9;approved_load=8'h31;live_load=8'h31;
            tag=13'h1221;word_q=16'h1401;cause=0;
            writes=0;starts=0;other_starts=0;pulses=0;payload=0;saved=0;
            cycle();main_ok=1;hold_ok=1;cycle();if(!ready)$fatal(1,"neutral");
        end
    endtask
    task automatic arm;
        begin approve=1;cycle();approve=0;end
    endtask
    task automatic good;
        begin
            if(starts!=1||other_starts||writes!=1||word_q!=16'h1402||cause!=2)$fatal(1,"positive");
        end
    endtask
    task automatic stop_swap(input integer how);
        begin
            case(how)
             0:owner_live=0;
             1:live_load=8'h32;
             2:verified_local=0;
             3:changed=1;
             4:enrolled=8'hda;
             5:begin live_load=8'h32;approved_load=8'h32;end
             6:tag=13'h1223;
            endcase
        end
    endtask
    task automatic restore;
        begin
            owner_live=1;live_load=8'h31;approved_load=8'h31;verified_local=1;changed=0;enrolled=8'hd9;tag=13'h1221;
        end
    endtask
    task automatic fail_main;
        begin main_ok=0;#1;compare();end
    endtask
    initial begin
        legal=0;checks=0;answers=0;swaps=0;cut_tests=0;
        // Every possible payload in the inherited 13-bit request space.
        for(i=0;i<8192;i=i+1)begin
            boot();tag=i[12:0];arm();cycle();cycle();
            if(i==13'h1221)begin good();legal=legal+1;end
            else if(writes||starts||other_starts||cause)$fatal(1,"tag %h",tag);
        end
        $display("tag_cases 8192 accepted %0d",legal);
        // Change the owner pin, supporting the other device only in its own
        // trial. The second gate sees a private durable word on its valid path.
        for(i=0;i<256;i=i+1)begin
            boot();enrolled=i[7:0];arm();
            if(i==8'hda)begin
                if(!other_wr||wr)$fatal(1,"device direction");
                cycle();word_q=16'h1402;cycle();
                if(other_starts!=1||starts)$fatal(1,"positive spare");
            end else begin
                cycle();cycle();
                if(i==8'hd9)good();else if(starts||other_starts||writes)$fatal(1,"wrong device");
            end
        end
        for(i=0;i<256;i=i+1)begin
            boot();live_load=i[7:0];arm();cycle();cycle();
            if(i==8'h31)good();else if(writes||starts||cause)$fatal(1,"wrong session");
        end
        $display("device_cases 256 load_cases 256");
        for(i=0;i<7;i=i+1)for(j=0;j<3;j=j+1)begin
            boot();arm();
            if(j==0)stop_swap(i);
            cycle();if(j==0)restore();
            if(j==1)stop_swap(i);
            // True disconnect/return between samples. Every protected
            // binding change must pulse changed, even if the ID returns.
            if(j==2)begin stop_swap(i);changed=1;#1;restore();#1;end
            cycle();
            if(starts||writes!=1||word_q!=16'h1402||!cause||cause==2)$fatal(1,"late change %0d %0d",i,j);
            swaps=swaps+1;
        end
        $display("late_denials %0d",swaps);
        boot();verified_local=0;arm();cycle();cycle();
        if(writes||starts||cause)$fatal(1,"host supplied correct label");
        boot();arm();durable=0;cycle();cycle();if(starts||writes||cause!=4)$fatal(1,"no commit");
        boot();arm();cycle();word_q=16'h1401;cycle();if(starts||cause!=4)$fatal(1,"bad readback");
        // Lose main power before request, before seal, between seal and
        // decision or after release. Old high controls are not fresh grants.
        for(i=0;i<=3;i=i+1) begin
            boot();if(i>=1)arm();if(i>=2)cycle();if(i>=3)cycle();
            fail_main();approve=1;cycle();main_ok=1;repeat(5)cycle();
            if(starts!=(i==3)||writes!=(i>=2)||other_starts)$fatal(1,"main cut");
            if(i>=2)begin
                fail_main();approve=0;main_ok=1;cycle();arm();cycle();cycle();
                if(starts!=(i==3)||writes!=1)$fatal(1,"spent replay");
            end
        end
        $display("main_cuts 4 invalid_source_and_commit 3");
        // Cut the independent recorder after every prefix of the frame.
        // Keep the main gate live. Record every half-period for full frames.
        for(mode=0;mode<3;mode=mode+1)for(cut=-1;cut<=86;cut=cut+1)begin
            boot();arm();cycle();
            if(mode==1)owner_live=0;
            if(mode==2)live_load=8'h32;
            expect_label=mode==0?2:(mode==1?1:4);
            if(cut<0)hold_ok=0;
            cycle();
            if(cause!=expect_label||starts!=(mode==0)||writes!=1)$fatal(1,"decision");
            for(edge_index=0;edge_index<=86;edge_index=edge_index+1)begin
                if(cut==86)$display("wire %0d %0d %0d %0d %0d %0d",mode,edge_index,cs_n,sck,mosi,done);
                if(edge_index==cut)hold_ok=0;
                cycle();
            end
            if(starts!=(mode==0)||writes!=1||word_q!=16'h1402)$fatal(1,"coupled");
            if(pulses==40)begin
                if(payload[39:8]!==32'h06020042||payload[7:0]!=17*expect_label)$fatal(1,"wire");
                saved=payload[7:0];
            end
            if((pulses==40)!=(cut>=83))$fatal(1,"wrong final bit %0d %0d",pulses,cut);
            #1;
            if(conflict || (saved!=0 && (!receipt_valid||recovered!=expect_label)) ||
                (saved==0 && (recovered||receipt_valid)))$fatal(1,"label");
            cut_tests=cut_tests+1;
        end
        $display("writer_cuts %0d",cut_tests);
        // Removing main power after capture still lets the protected observer finish.
        for(i=0;i<3;i=i+1)begin
            boot();arm();cycle();if(i==1)owner_live=0;if(i==2)changed=1;
            cycle();fail_main();repeat(86)cycle();
            if(pulses!=40||!done||!cs_n||payload[7:0]!=(i==0?34:i==1?17:68))$fatal(1,"isolated read");
        end
        // The bench viewer consumes these exact integrated observations.
        // Inputs change on the final decision except a mismatched enrollment
        // or host-only source, which must fail before an attempted spend.
        for(i=0;i<6;i=i+1)begin
            boot();
            if(i==3)enrolled=8'hda;
            if(i==4)verified_local=0;
            arm();cycle();
            if(i==1)owner_live=0;
            if(i==2)live_load=8'h32;
            if(i==5)fail_main();
            cycle();
            if(starts!=(i==0) || writes!=(i!=3&&i!=4))$fatal(1,"fixture");
            fail_main();repeat(86)cycle();
            if(i<3)begin
                if(!done || pulses!=40 || payload[7:0]!=(i==0?34:i==1?17:68))$fatal(1,"observer");
            end else if(done||pulses||cause)$fatal(1,"invented event");
            $display("scene %0d %0d %0d %0d %0d %0d",i,writes,starts,cause,word_q,payload[7:0]);
        end
        $display("isolated_finishes 3 paired_checks %0d",checks);
        $finish;
    end
endmodule
