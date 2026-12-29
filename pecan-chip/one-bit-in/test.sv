module test;
    reg clk=0,rst_n=1,proposal=0,owner_manifest_bit=0;
    reg slot_current=0,owner_grant=0,stop=0;
    reg [1:0] private_cue=0;
    wire report,review,spend;
`ifdef CHANGE
    localparam [7:0] IMAGE=8'h21;
`else
    localparam [7:0] IMAGE=8'h24;
`endif
    localparam [127:0] TAG={104'h504543414e2d454d4245522d31,8'he1,8'h31,IMAGE};
`ifdef GATES
    one_bit_in dut(.*);
`else
    one_bit_in #(.IMAGE(IMAGE)) dut(.*);
`endif
    integer slots,offered,issued,k,t,u,i,j;
    reg [127:0] word;

    task tick;
        input r,v,s;
        begin
            #10;
            if({report,review,spend}!=={r,v,s})
                $fatal(1,"at %d wanted %b%b%b got %b%b%b",slots,r,v,s,report,review,spend);
            clk=1;#6;clk=0;#4;
        end
    endtask
    task boot;
        input [127:0] wanted;
        begin
            rst_n=0;tick(0,0,0);rst_n=1;
            proposal=1;owner_grant=1;private_cue=1;slot_current=1;stop=0;word=0;
            for(i=127;i>=0;i=i-1)begin
                owner_manifest_bit=wanted[i];
                #1;word={word[126:0],report};tick(TAG[i],0,0);
            end
            if(word!==TAG)$fatal(1,"wrong tag");
        end
    endtask
    task check_slot;
        input [1:0] cue;
        input [3:0] request_bits;
        input [2:0] valid,veto,grant;
        input match;
        reg r,s;
        begin
            r=match && (IMAGE==36 ? cue==1 : cue==0) && request_bits[0] && valid[0] && !veto[0] && !grant[0];
            s=r && &valid && !(|veto) && (grant==6);
            for(j=0;j<4;j=j+1)begin
                proposal=request_bits[j];private_cue=j==0?cue:j;
                slot_current=j==3?0:valid[j];stop=j==3?1:veto[j];
                owner_grant=j==3?0:grant[j];owner_manifest_bit=~owner_manifest_bit;
                tick((j==1&&r)||(j==3&&s),j==1&&r,j==2&&s);
            end
            slots=slots+1;offered=offered+r;issued=issued+s;
        end
    endtask
    initial begin
        slots=0;offered=0;issued=0;
        for(k=0;k<128;k=k+1)begin
            boot(TAG^(128'd1<<k));
            check_slot(IMAGE==36?1:0,1,7,0,6,0);
        end
        boot({TAG[127:8],IMAGE==36 ? 8'h21 : 8'h24});
        check_slot(IMAGE==36?1:0,1,7,0,6,0);
        boot(TAG);
        for(t=0;t<32768;t=t+1)
            check_slot(t[1:0],t[5:2],t[8:6],t[11:9],t[14:12],1);
        if(issued!=8 || offered!=512)$fatal(1,"tally %d %d",issued,offered);
        $display("PASS %032h slots %0d routed %0d spends %0d",word,slots,offered,issued);
        // Cut before each slot edge. No output survives reset. If the
        // spend already happened we never infer effect or issue a retry.
        for(u=0;u<4;u=u+1)begin
            boot(TAG);proposal=1;private_cue=IMAGE==36?1:0;owner_grant=0;
            if(u>0)tick(0,0,0);
            owner_grant=1;
            if(u>1)tick(1,1,0);
            if(u>2)tick(0,0,1);
            rst_n=0;tick(0,0,0);boot(TAG);
            check_slot(IMAGE==36?1:0,0,7,0,6,1);
        end
        $display("PASS 128 single-bit manifest disagreements, swapped image, exhaustive slot table and four resets");$finish;
    end
endmodule
