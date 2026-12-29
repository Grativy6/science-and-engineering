module bench_link;
    reg clk=0, run=0;
    reg [7:0] bus=0;
    wire done,accept;
    wire [62:0] serial;
    every_reader reader(.*);
    task tick;
        begin #10;clk=1;#7;clk=0;#3;end
    endtask
    integer f,i,k,yes,at,swap,cut,n;
    reg [124:0] a,b;
    reg [24:0] right;
    reg [62:0] want;
    reg [124:0] actual;
    task quiet;
        begin if({done,accept,serial}!==0)$fatal(1,"early or stale verdict %d %d",i,k);end
    endtask
    initial begin
        f=$fopen("orders.txt","r"); if(!f)$fatal(1,"missing orders");
        n=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %d %d %d %d %h",i,a,b,right,at,swap,cut,yes,want)==9)begin
                run=0;tick;quiet;run=1;actual=0;
                for(k=0;k<=32;k=k+1)begin
                    if(k<25)begin
                        bus=right[k] ? b[124:120] : a[124:120];
                        a=a<<5;b=b<<5;
                    end else bus=(k==32)?32:0;
                    if(k==at)bus=bus^swap;
                    if(k<25)actual={actual[119:0],bus[4:0]};
                    if(k==cut)begin run=0;#3;quiet;end
                    tick;
                    if(k==cut)run=1;
                    if(k<32 || cut>=0)quiet;
                    else if(done!==1 || accept!==(yes==1) || serial!==want)
                        $fatal(1,"wrong verdict %d %h got %d %h wanted %d %h",i,actual,accept,serial,yes,want);
                end
                $display("FRAME %0d %032h %0d %0d %016h",i,actual,done,accept,serial);
                n=n+1;
            end
        end
        $display("PASS %d listens",n);$finish;
    end
endmodule
