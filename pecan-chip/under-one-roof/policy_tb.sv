module policy_tb;
    reg [15:0] stored;
    reg [9:0] offers;
    reg [1:0] op;
    reg [3:0] target;
    reg paused;
    wire [15:0] candidate;
    wire [9:0] winner;
    wire valid;
    integer fd,num,x,p,o,t,b,y,k,count;
    house_policy test(.*);
    initial begin
        fd=$fopen("reference.txt","r");if(!fd)$fatal(1,"reference");count=0;
        while(!$feof(fd))begin
            num=$fscanf(fd,"%d%d%d%d%d%d%d\n",x,p,o,t,b,y,k);
            if(num!=7)$fatal(1,"format");
            stored=x;offers=p;op=o;target=t;paused=b;#1;
            if(candidate!==y[15:0] || winner!==k[9:0] || valid!==(x<52488))
                $fatal(1,"at %0d state %d mask %d op %d target %d result %d vs %d winner %d vs %d",count,x,p,o,t,candidate,y,winner,k);
            count=count+1;
        end
        if(count<120000)$fatal(1,"insufficient policy cases");
        $display("PASS combinational policy %0d comparisons",count);
        $finish;
    end
endmodule

module race_tb #(parameter ATOMIC=1);
    reg clk=0,rst=0,paused=0;
    reg [9:0] offers=0;
    reg [1:0] op=0;
    reg [3:0] target=0;
    wire [1:0] lamps;
    wire idle,hold,ack;
    integer hits=0,last=-1,i,waited;
    pecan_house #(.ATOMIC(ATOMIC)) chip(clk,rst,paused,offers,op,target,lamps,idle,hold,ack);
    task step;
        integer j;
        begin
            #1;clk=1;#1;
            if(hold)$fatal(1,"bad record");
            if(lamps!=0)begin
                if(lamps==3 || paused || !rst)$fatal(1,"bad pulse");
                hits=hits+1;
                for(j=0;j<10;j=j+1)if(chip.start[j])last=j;
                if(chip.start!==(1<<last)||lamps!==(1<<(last%2)))$fatal(1,"wrong lamp");
            end
            clk=0;#1;
        end
    endtask
    task reboot;
        begin rst=0;step();rst=1;step();if(!idle)$fatal(1,"restart");end
    endtask
    task admin(input integer cmd,input integer source);
        begin
            op=cmd;target=source;step();op=0;waited=0;
            while(!idle && waited<12)begin step();waited=waited+1;end
            if(!idle)$fatal(1,"hang");
        end
    endtask
    task serve(input integer mask,input integer want);
        integer previous;
        begin
            previous=hits;offers=mask;step();offers=0;repeat(9)step();
            if(!idle || (want<0 ? hits!=previous : (hits!=previous+1||last!=want)))
                $fatal(1,"wanted %d observed %d",want,last);
        end
    endtask
    initial begin
        reboot();
        for(i=0;i<8;i=i+1)admin(1,i);
        if(chip.current!==16'h6680)$fatal(1,"eight grants");
        for(i=0;i<8;i=i+1)begin
            serve(1023,2*(i%4)+i/4);reboot();
        end
        serve(1023,-1);
        if(hits!=8 || chip.current!==16'hcd00)$fatal(1,"duplicate after restart");
        admin(3,0); // BA enters with both permissions empty
        serve(1023,-1);
        // Eight retired trits were 0xCD00. Drop 8*(2+3*2) and set bit 2.
        if(chip.current!==16'hccc4)$fatal(1,"reassignment did not clear exactly the two Cinder slots");
        admin(1,0);serve(1,-1); // old panel target is stale
        admin(1,8);serve(1,-1);serve(256,8);
        admin(3,0);admin(1,8);serve(256,-1); // no epoch wrap
        admin(1,9);paused=1;admin(2,9);paused=0;serve(512,-1);
        if(hits!=9)$fatal(1,"grant transfer");
        $display("PASS private owner %0d: eight offers with restart after each, stale AB, fresh BA, no wrap, withdrawal",ATOMIC);
        $finish;
    end
endmodule
