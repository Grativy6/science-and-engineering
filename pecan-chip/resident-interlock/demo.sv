// Same ordered inputs reach both the real loader and a count-blind control.
module demo;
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
    interlock lane(.*);
    integer count,turn,writes,starts,i,mode;
    reg [15:0] new_q;
    reg [3:0] loaded;
    task automatic event_step(input integer kind);
        begin
            #1;
            if(load_write)begin count=count+1;loaded[part]=1;end
            if(wr)writes=writes+1;
            new_q=wr?wdata:word_q;
            clk=1;#1;word_q=new_q;#1;clk=0;#1;
            if(blink)starts=starts+1;
            $display("%0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",mode,turn,kind,resident,loaded,bound,ready,stage,draft,word_q,blink,writes);
            turn=turn+1;
        end
    endtask
    initial begin
        for(mode=0;mode<5;mode=mode+1)begin
            clk=0;main_ok=0;replace=0;part_valid=0;finish=0;approve=0;
            owner_live=1;helper=0;durable=1;part=0;part_data=0;local_input=0;
            enrolled=8'hd9;approved_load=8'h31;draft_a=8'h2a;draft_b=8'h71;
            tag=13'h1221;word_q=16'h1401;count=0;writes=0;starts=0;turn=0;loaded=0;
            event_step(0);
            main_ok=1;replace=1;event_step(1);replace=0;event_step(2);
            for(i=0;i<4;i=i+1)begin
                part_valid=!(i==3 && mode==1);part=i;part_data=(8'h24>>(i*2)) & 3;
                if(i==2 && mode==2)part_data=1;
                event_step(part_valid?3+i:7);
            end
            part_valid=0;finish=1;event_step(8);finish=0;event_step(9);event_step(10);event_step(11);
            approve=1;local_input=1;event_step(12);
            approve=0;local_input=0;if(mode==3)helper=1;
            event_step(mode==3?14:13);
            if(mode==4)replace=1;
            event_step(mode==4?15:16);replace=0;
        end
        $finish;
    end
endmodule
