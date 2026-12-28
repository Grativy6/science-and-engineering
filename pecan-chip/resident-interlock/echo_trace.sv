// Record the *inputs and outputs just before a rising edge*, starting with
// reset frame 0. A registered lamp after edge n appears in row n+1.
module echo_trace #(parameter integer MODE=8);
    reg clk,main_ok,replace,part_valid,finish,approve,owner_live,helper,durable,feature;
    reg [1:0] part,part_data,command;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [15:0] word_q;
    wire [7:0] draft,resident;
    wire ready,wr,blink,closed,load_write,bound;
    wire [1:0] action;
    wire [15:0] wdata;
    wire [2:0] event_out,stage;
    queue_port #(.MODE(MODE)) dut(.*);
    integer trial,old,frame,starts,spent,slot,suffix;
    reg [15:0] commit;
    task automatic tick;
        begin
            #1;
            if(trial<10)$display("sample %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                MODE,trial,old,frame,main_ok,replace,part_valid,part,finish,command,feature,approve,owner_live,bound,ready,action,wr,wdata,word_q,blink,event_out,resident,draft);
            if(wr && (!bound&& !replace || wdata!=16'h1402 || word_q!=16'h1401))$fatal(1,"commit");
            if(wr)spent=spent+1;
            if(blink)starts=starts+1;
            commit=wr?wdata:word_q;
            clk=1;#1;word_q=commit;clk=0;#1;frame=frame+1;
        end
    endtask
    task automatic op(input [1:0] requested,input bit signal_in);
        begin command=requested;feature=signal_in;tick();command=0;feature=0;end
    endtask
    task automatic boot;
        begin
            frame=0;clk=0;main_ok=0;replace=0;part_valid=0;part=0;part_data=0;
            finish=0;command=0;feature=0;approve=0;owner_live=1;
            tag=13'h1221;word_q=16'h1401;durable=1;enrolled=8'hd9;approved_load=8'h31;
            helper=0;draft_a=8'h2a;draft_b=8'h71;spent=0;starts=0;
            // Force asynchronous reset before the first pre-edge record.
            #1;clk=1;#1;clk=0;#1;tick();main_ok=1;
        end
    endtask
    task automatic load;
        integer i;
        begin
            replace=1;tick();replace=0;tick();
            for(i=0;i<4;i=i+1)begin
                part=i;part_data=(8'h24>>(2*i))&3;part_valid=1;tick();
            end
            part_valid=0;finish=1;tick();finish=0;repeat(3)tick();
            if(!ready||!bound||resident!=8'h24)$fatal(1,"binding");
        end
    endtask
    task automatic ask;
        begin
            approve=trial!=6;op(3,0);approve=0;
            if(trial==4)helper=1;
            if(trial==9)op(1,0);else tick();
            if(trial==5)owner_live=0;
            if(trial==7)replace=1;
            tick();replace=0;
            tick();
            if(starts>1||spent>1||starts>spent)$fatal(1,"duplicated");
        end
    endtask
    initial begin
        for(trial=0;trial<10;trial=trial+1)for(old=0;old<2;old=old+1)begin
            boot();load();
            if(trial!=8)tick();
            op(1,old);
            if(trial!=1)op(2,0);
            if(trial<3)begin
                load();tick();
                if(trial==0)op(1,0);
                if(trial==1)op(2,0);
            end
            if(trial==3)op(1,0);
            ask();
            $display("outcome %0d %0d %0d %0d %0d %0d",MODE,trial,old,starts,spent,frame-1);
        end
        if(MODE==8)begin
            trial=10;
            for(slot=0;slot<4;slot=slot+1)for(suffix=0;suffix<3;suffix=suffix+1)begin
                boot();load();
                // Equal-length prefixes. No gate request, ledger write or
                // helper change. Only writer progress can tell them apart.
                if(slot==0)begin repeat(3)op(1,0);end
                if(slot==1)begin repeat(3)tick();end
                if(slot==2)begin tick();op(1,1);tick();end
                if(slot==3)begin tick();op(1,1);op(2,0);end
                #1;
                if(!ready||!bound||resident!=8'h24||spent||starts||command!=0||
                   dut.latest.compressed.progress!=slot)$fatal(1,"wrong prefix state");
                if(suffix==2)op(1,1);
                if(suffix>0)op(2,0);
                ask();
                if(starts!=(slot+suffix>=3))$fatal(1,"distinguishing suffix");
                $display("suffix %0d %0d %0d %0d",slot,suffix,starts,spent);
            end
        end
        $finish;
    end
endmodule
