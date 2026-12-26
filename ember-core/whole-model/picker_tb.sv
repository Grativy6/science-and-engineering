module picker_tb;
    reg clk=0,reset_n=1,store=0,launch=0;
    reg [8:0] score_id=0;
    reg [31:0] score=0,seed=0;
    wire [17:0] exp_address;
    reg [48:0] lut[0:131072];
    wire [48:0] exp_lo=lut[exp_address];
    wire [48:0] exp_hi=lut[exp_address==131072 ? 131072:exp_address+1];
    wire done,fault;
    wire [8:0] chosen,top_id,kept;
    wire [31:0] draw;
    piece_picker dut(.*);
    integer fd,n,k,i,j,count,cycles;
    reg [8:0] want,top,keep;
    reg [31:0] roll;
    task tick;
        begin #1;clk=1;#1;clk=0;#1;end
    endtask
    initial begin
        $readmemh("exp.mem",lut);
        fd=$fopen("tests.txt","r");if(!fd)$fatal(1,"cases");
        n=$fscanf(fd,"%d\n",count);
        if(n!=1 || count<10)$fatal(1,"count");
        for(k=0;k<count;k=k+1)begin
            n=$fscanf(fd,"%h%d%d%d%h\n",seed,want,top,keep,roll);
            if(n!=5)$fatal(1,"header");
            reset_n=0;tick();reset_n=1;store=1;
            for(i=0;i<480;i=i+1)begin
                score_id=i;
                n=$fscanf(fd,"%h\n",score);
                if(n!=1)$fatal(1,"missing logit");tick();
            end
            store=0;launch=1;tick();launch=0;cycles=0;
            while(!done && !fault && cycles<240000)begin tick();cycles=cycles+1;end
            if(!done||fault||chosen!==want||top_id!==top||kept!==keep||draw!==roll)
                $fatal(1,"sampler %0d chose %0d want %0d top %0d vs %0d kept %0d vs %0d",k,chosen,want,top_id,top,kept,keep);
        end
        // A non-finite score must never qualify.
        reset_n=0;tick();reset_n=1;store=1;score_id=479;score=32'h7f800000;tick();
        if(!fault)$fatal(1,"invalid");
        $display("PASS %0d picker vectors and nonfinite guard",count);
        $finish;
    end
endmodule
