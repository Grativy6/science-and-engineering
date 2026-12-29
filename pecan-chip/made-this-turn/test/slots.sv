// Compare one old four-edge slot and one new six-edge slot on the same
// histories. The earlier listener is sampled at logical delivery. The new
// gate sees the software line only at capture. Separate clocks below only
// align the two independent fixtures, never an interface feature.
module slots;
    reg clk=0,old_clk=0,rst_n=1;
    reg proposal=0,owner_manifest_bit=0,slot_current=0,owner_grant=0,stop=0;
    reg [1:0] private_cue=0;
    wire report,review,spend,previous_report,previous_review,previous_spend;
`ifdef SWAP
    localparam [7:0] PROGRAM=8'h21;
    localparam [1:0] ASK=0;
`else
    localparam [7:0] PROGRAM=8'h24;
    localparam [1:0] ASK=1;
`endif
    localparam [127:0] TAG={120'h504543414e2d454d4245522d31e131,PROGRAM};
`ifdef CELLS
    made_this_turn newer(.*);
`else
    made_this_turn #(.IMAGE(PROGRAM)) newer(.*);
`endif
    // The old mapped comparison is the unchanged 24 image. The 21 build
    // runs independently. Its companion outputs are excluded.
`ifndef SWAP
    one_bit_in prior(.clk(old_clk),.report(previous_report),.review(previous_review),.spend(previous_spend),.*);
`else
    assign previous_report=0;assign previous_review=0;assign previous_spend=0;
`endif
    integer n,idx,j,k,m,cuts,spent,routed,old_spent,old_routed;
    integer fresh_only,stale_only,t;
    function automatic [5:0] old_level(input integer base,input integer limit);
        integer z;
        begin
            for(z=0;z<6;z=z+1)old_level[z]=(base+z>=0 && base+z<=limit);
        end
    endfunction
    reg [127:0] read_tag;
    task clocks;
        input old_too;
        begin clk=1;old_clk=old_too;#7;clk=0;old_clk=0;#5;end
    endtask
    task boot;
        input [127:0] expected;
        begin
            rst_n=0;#10;
            if({report,review,spend,previous_report,previous_review,previous_spend}!==0)$fatal(1,"reset");
            clocks(1);rst_n=1;read_tag=0;
            proposal=1;slot_current=1;owner_grant=1;private_cue=ASK;stop=0;
            for(idx=127;idx>=0;idx=idx-1)begin
                owner_manifest_bit=expected[idx];#10;
                if(report!==TAG[idx] || {review,spend}!==0)$fatal(1,"tag");
`ifndef SWAP
                if(previous_report!==TAG[idx] || {previous_review,previous_spend}!==0)$fatal(1,"old tag");
`endif
                read_tag={read_tag[126:0],report};clocks(1);
            end
            if(read_tag!==TAG)$fatal(1,"readback");
        end
    endtask
    task trial;
        input [5:0] wave,valid,veto,grant;
        input [1:0] cue;
        input compatible;
        input integer cut;
        input integer log_id;
        reg r,s,orr,oss;
        reg [1:0] now,old;
        reg [5:0] good;
        begin
            good=valid&~veto;
            r=compatible && (&good[2:0]) && !(|grant[2:0]) && wave[1] && cue==ASK;
            s=r && (&good[4:3]) && (&grant[4:3]);
`ifndef SWAP
            orr=compatible && good[2] && !grant[2] && wave[2] && cue==1;
            oss=orr && (&good[4:3]) && (&grant[4:3]);
`else
            orr=0;oss=0;
`endif
            now=0;old=0;
            for(j=0;j<6;j=j+1)begin
                slot_current=valid[j];owner_grant=grant[j];stop=veto[j];
                owner_manifest_bit=~owner_manifest_bit;private_cue=cue;proposal=wave[j];
                if(j==cut)rst_n=0;
                #10;
                if(!rst_n)begin
                    if({report,review,spend,previous_report,previous_review,previous_spend}!==0)$fatal(1,"cut");
                end else begin
                    if({report,review,spend}!=={(j==3&&r)||(j==5&&s),j==3&&r,j==4&&s})
                        $fatal(1,"new %0d phase %d wave %b",n,j,wave);
                    if(j>=2 && {previous_report,previous_review,previous_spend}!=={(j==3&&orr)||(j==5&&oss),j==3&&orr,j==4&&oss})
                        $fatal(1,"old %0d phase %d",n,j);
                    if(j==3)begin now[1]=report;old[1]=previous_report;end
                    if(j==5)begin now[0]=report;old[0]=previous_report;end
                end
                clocks(j>=2);
            end
            if(cut<0)begin
                n=n+1;spent=spent+now[0];routed=routed+now[1];
                old_spent=old_spent+old[0];old_routed=old_routed+old[1];
                fresh_only=fresh_only+(now[0]&&!old[0]);
                stale_only=stale_only+(!now[0]&&old[0]);
                if(log_id>=0)$display("CASE %0d %02b %02b",log_id,old,now);
            end
        end
    endtask
    integer f,id,w,v,h,g,c,match;
    reg [5:0] valid,veto;
    initial begin
        n=0;spent=0;routed=0;old_spent=0;old_routed=0;fresh_only=0;stale_only=0;
        boot(TAG);
        // Independent choices at all six wire positions include every
        // pre-held, late, repeated, alternating and coincident pulse.
        for(m=0;m<13;m=m+1)begin
            valid=63;veto=0;
            if(m>=1 && m<=6)valid=63^(1<<(m-1));
            if(m>=7)veto=1<<(m-7);
            for(k=0;k<8192;k=k+1)trial(k[5:0],valid,veto,{1'b0,k[12:8]},k[7:6],1,-1,-1);
        end
        if(n!=106496 || spent!=96)$fatal(1,"exhaustive tally %d",spent);
        $display("GRID %032h %0d trials, %0d reviews %0d spends",read_tag,n,routed,spent);
`ifndef SWAP
        $display("PRIOR %0d reviews %0d spends, old only %0d new only %0d",old_routed,old_spent,stale_only,fresh_only);
`endif
        for(k=0;k<128;k=k+1)begin
            boot(TAG^(128'd1<<k));
            trial(6,63,0,24,ASK,0,-1,-1);
        end
        for(cuts=0;cuts<6;cuts=cuts+1)begin
            boot(TAG);trial(6,63,0,24,ASK,1,cuts,-1);
            boot(TAG);trial(0,63,0,24,ASK,1,-1,-1);
        end
        $display("PASS manifest 128, reset 6, clean reboot 6");
        // Local capture of a real first offer at time 0, but no grant.
        // Bit i of k below is a physical echo i+1 ticks later. No extra
        // software decisions. The second capture happens at time 6.
        boot(TAG);
        for(k=0;k<1024;k=k+1)begin
            trial({k[3:0],2'b10},63,0,0,ASK,1,-1,-1);
            t=spent;
            trial(k[9:4],63,0,24,ASK,1,-1,-1);
            if(spent-t!=k[5])$fatal(1,"echo timing %d",k);
            $display("ECHO %0d %0d",k,spent-t);
        end
        // If all copies end by D, leave floor(D/6) slots ineligible.
        // Hold the old proposal high through every possible old edge.
        for(k=0;k<=36;k=k+1)begin
            trial(old_level(-1,k),63,0,0,ASK,1,-1,-1);
            t=spent;
            for(m=0;m<k/6;m=m+1)trial(old_level(5+6*m,k),0,0,24,ASK,1,-1,-1);
            // In the eligible slot the old level can only reach Open.
            trial((k%6==5)?1:0,63,0,24,ASK,1,-1,-1);
            if(spent!=t)$fatal(1,"cooldown %d",k);
            trial(2,63,0,24,ASK,1,-1,-1);
            if(spent!=t+1)$fatal(1,"clean offer %d",k);
        end
        $display("PASS 37 bounded cooldowns and live recovery");
`ifndef SWAP
        boot(TAG);
        f=$fopen("cases.txt","r");if(!f)$fatal(1,"cases.txt");
        while(!$feof(f))begin
            if($fscanf(f,"%d %d %d %d %d %d",id,w,v,h,g,c)==6)trial(w,v,h,g,c,1,-1,id);
        end
`endif
        $finish;
    end
endmodule
