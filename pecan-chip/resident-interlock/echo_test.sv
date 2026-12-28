// Exercise warm and cold reloads in the actual clocked G1 fixture.
// For any given row the pre-reload feature is the only difference between pairs.
module echo_test #(parameter integer MODE=3);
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
    echo #(.MODE(MODE)) dut(.*);
    integer trial,old,cold,swap,starts,spent,cases,expected,proposals,answer;
    reg [15:0] new_q;
    task automatic step;
        begin
            #1;
            if(draft!==(helper?draft_b:draft_a))$fatal(1,"helper");
            if(load_write&&(bound||wr||blink))$fatal(1,"exclusion");
            if(action!=0)proposals=proposals+1;
            if(wr)begin
                if(wdata!=16'h1402||word_q!=16'h1401)$fatal(1,"unexpected update");
                spent=spent+1;
            end
            new_q=wr?wdata:word_q;
            clk=1;#1;word_q=new_q;#1;
            if(blink)starts=starts+1;
            clk=0;#1;
        end
    endtask
    task automatic load_image;
        integer i;
        begin
            command=0;feature=0;approve=0;replace=1;step();replace=0;step();
            for(i=0;i<4;i=i+1)begin
                part=i;part_data=(8'h24>>(2*i))&3;part_valid=1;step();
            end
            part_valid=0;finish=1;step();finish=0;repeat(4)step();
            if(!ready||!bound||resident!=8'h24||!dut.primed)$fatal(1,"load");
        end
    endtask
    task automatic operation(input [1:0] op,input bit cue_bit);
        begin command=op;feature=cue_bit;step();command=0;feature=0;end
    endtask
    initial begin
        cases=0;
        for(trial=0;trial<7;trial=trial+1)
        for(old=0;old<2;old=old+1)
        for(cold=0;cold<2;cold=cold+1)
        for(swap=0;swap<2;swap=swap+1)begin
            clk=0;main_ok=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;
            command=0;feature=0;approve=0;owner_live=1;helper=0;durable=1;
            word_q=16'h1401;enrolled=8'hd9;approved_load=8'h31;
            draft_a=8'h2a;draft_b=8'h71;tag=13'h1221;
            starts=0;spent=0;proposals=0;step();main_ok=1;load_image();
            operation(1,old);
            if(trial!=1)operation(2,0);
            if(cold)begin main_ok=0;step();main_ok=1;end
            load_image();
            if(proposals||spent||starts)$fatal(1,"early");
            // 0 submit stale queue, 1 rebuild from stale cue, 2 quiet cue
            // then submit old queue. 3..6 are fresh admission controls.
            if(trial==1)operation(2,0);
            if(trial==2)operation(1,0);
            if(trial>=3)begin operation(1,1);operation(2,0);end
            approve=trial!=5;operation(3,0);approve=0;helper=swap;
            step();
            if(trial==4)owner_live=0;
            if(trial==6)replace=1;
            step();replace=0;step();
            expected=trial>=3;
            if(old&&!cold)case(trial)
              0:expected=MODE==0||MODE==1;
              1:expected=MODE==0||MODE==2;
              2:expected=MODE==0||MODE==1||MODE==5;
            endcase
            answer=expected && trial!=4 && trial!=5 && trial!=6;
            if(starts!=answer || proposals!=expected || spent!=(expected && trial!=5))
                $fatal(1,"mode %0d row %0d history %0d cold %0d proposals %0d spent %0d starts %0d",MODE,trial,old,cold,proposals,spent,starts);
            $display("case %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",MODE,trial,old,cold,swap,proposals,spent,starts,word_q,draft);
            cases=cases+1;
        end
        $display("PASS %0d %0d",MODE,cases);
        $finish;
    end
endmodule
