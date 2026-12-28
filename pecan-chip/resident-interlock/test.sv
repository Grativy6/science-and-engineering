module test;
    reg clk,main_ok,replace,part_valid,finish,approve,owner_live,helper,durable;
    reg [1:0] part,part_data,local_input;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [15:0] word_q;
    wire [7:0] draft,resident;
    wire ready,wr,blink,closed,load_write,bound;
    wire [1:0] action;
    wire [15:0] wdata;
    wire [2:0] event_out,stage;
    interlock dut(.*);
    integer loads,spent,starts,checks,success,i,j,h,g,p,v,t,valid,trials,answers,cut,swaps;
    reg [7:0] old_image;
    reg updating;
    reg [15:0] next_word;
    reg [2:0] old_stage;
    task automatic inspect;
        begin
            checks=checks+1;
            if(draft!==(helper?draft_b:draft_a))$fatal(1,"no draft");
            if(!main_ok&&(load_write||bound||blink||wr||ready||closed))$fatal(1,"power");
            if(load_write&&(!closed||wr||ready||blink||bound))$fatal(1,"torn path");
            if(bound&&(resident!=8'h24||stage!=5))$fatal(1,"wrong program");
            if(!bound&&action!=0)$fatal(1,"leaked action");
            if(wr&&wdata!=16'h1402)$fatal(1,"word mismatch");
        end
    endtask
    task automatic step;
        begin
            #1;inspect();updating=load_write;old_image=resident;old_stage=stage;
            if(updating)loads=loads+1;
            next_word=word_q;
            if(wr&&durable)begin spent=spent+1;next_word=wdata;end
            clk=1;#1;word_q=next_word;#1;inspect();
            if(main_ok&&old_image!=resident&&!updating)$fatal(1,"image bypass");
            if(blink)begin
                if(!bound||spent!=1||!owner_live||word_q!=16'h1402)$fatal(1,"wrong start");
                starts=starts+1;
            end
            clk=0;#1;inspect();
        end
    endtask
    task automatic boot;
        begin
            main_ok=0;clk=0;word_q=16'h1401;replace=0;part_valid=0;finish=0;
            approve=0;owner_live=1;helper=0;draft_a=8'h21;draft_b=8'hc8;
            part=0;part_data=0;local_input=0;enrolled=8'hd9;approved_load=8'h31;
            tag=13'h1221;durable=1;starts=0;spent=0;loads=0;step();
            main_ok=1;step();
        end
    endtask
    task automatic open_load;
        begin
            replace=1;step();replace=0;
            if(bound||load_write||closed)$fatal(1,"no break");
            step();if(!closed)$fatal(1,"cannot load");
        end
    endtask
    task automatic part_in(input integer n,input [7:0] data);
        begin
            part=n;part_data=(data>>(2*n))&3;part_valid=1;step();part_valid=0;
        end
    endtask
    task automatic send(input [7:0] data);
        integer b;
        begin
            for(b=0;b<4;b=b+1)part_in(b,data);
            finish=1;step();finish=0;step();step();step();
        end
    endtask
    task automatic bind_local;
        begin
            open_load();send(8'h24);
            if(!bound||!ready||resident!=8'h24)$fatal(1,"binding failed");
        end
    endtask
    task automatic ask;
        begin
            approve=1;local_input=1;step();approve=0;local_input=0;
        end
    endtask
    initial begin
        checks=0;trials=0;answers=0;valid=0;swaps=0;
        for(i=0;i<256;i=i+1)for(j=0;j<4;j=j+1)for(h=0;h<2;h=h+1)for(g=0;g<2;g=g+1)begin
            boot();open_load();send(i[7:0]);
            if(bound!==(i==36) || loads!=4)$fatal(1,"enrollment");
            valid=valid+bound;
            local_input=j;approve=g;helper=h;step();approve=0;local_input=0;helper=!h;
            step();step();step();
            success=i==36 && j==1 && g;
            if(starts!=success||spent!=success)$fatal(1,"bad admission");
            answers=answers+starts;trials=trials+1;
        end
        $display("image_cases %0d enrolled %0d starts %0d",trials,valid,answers);
        // Same resident label and same byte reloaded. A held old proposal
        // must not become a new request, even after a blank, partial or full load.
        for(t=0;t<3;t=t+1)begin
            boot();bind_local();
            if(t>0)ask();if(t>1)step();
            approve=1;local_input=1;open_load();send(8'h24);repeat(3)step();
            if(bound||starts||ready)$fatal(1,"held during load");
            $display("replace %0d prior_spent %0d total_parts %0d",t,spent,loads);
            approve=0;local_input=0;step();step();
            if(!ready)$fatal(1,"no fresh opportunity");
            ask();step();step();
            if(starts!=(t==0)||spent!=1)$fatal(1,"reused spent slot");
        end
        // Stop and restore the connection entirely between edges.
        for(t=0;t<2;t=t+1)for(p=0;p<3;p=p+1)begin
            boot();bind_local();ask();if(t)step();
            replace=p==0;part_valid=p==1;finish=p==2;#1;
            replace=0;part_valid=0;finish=0;#1;
            step();step();if(starts||loads!=4)$fatal(1,"short swap");
            swaps=swaps+1;
        end
        // A stale image already contains the correct bytes. Skipping even
        // one write, reordering or supplying extra pieces must block the port.
        for(i=0;i<4;i=i+1)begin
            boot();bind_local();open_load();
            for(j=0;j<i;j=j+1)part_in(j,8'h24);
            finish=1;step();finish=0;step();step();step();ask();step();step();
            if(starts||bound||spent)$fatal(1,"partial image");
        end
        for(i=0;i<4;i=i+1)for(j=0;j<4;j=j+1)if(i!=j)begin
            boot();bind_local();open_load();
            for(v=0;v<i;v=v+1)part_in(v,8'h24);
            part_in(j,8'h24);finish=1;step();finish=0;step();step();step();
            if(bound||spent||ready)$fatal(1,"wrong order");
        end
        boot();bind_local();open_load();for(j=0;j<4;j=j+1)part_in(j,8'h24);
        part_in(0,8'h24);finish=1;step();finish=0;repeat(4)step();
        if(bound||ready||spent)$fatal(1,"extra write");
        for(cut=0;cut<10;cut=cut+1)begin
            boot();open_load();
            for(i=0;i<cut;i=i+1)begin
                if(i<4)part_in(i,8'h24);
                else begin finish=i==4;step();finish=0;end
            end
            main_ok=0;step();approve=1;local_input=1;main_ok=1;repeat(6)step();
            if(bound||ready||starts||spent)$fatal(1,"boot replay");
            approve=0;local_input=0;bind_local();ask();step();step();
            if(starts!=1)$fatal(1,"broken control");
        end
        boot();bind_local();ask();step();owner_live=0;step();
        if(starts||spent!=1)$fatal(1,"owner veto");
        $display("PASS %0d checks, %0d short vetoes, 17 malformed loads, 10 restarts and last-edge owner stop",checks,swaps);
        $finish;
    end
endmodule
