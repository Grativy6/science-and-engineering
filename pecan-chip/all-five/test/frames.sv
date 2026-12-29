// One 33-slot frame per line, then one hold tick with all inputs changed.
// The bit masks arrive at the actual switch. The golden model uses neither
// this switch nor the implementation's predictor.
module frames;
    reg clk=0,run=0;
    reg [7:0] port_a,port_b;
    reg [4:0] enable_a,enable_b;
    wire done,accept;wire [62:0] serial;
    all_five dut(clk,run,port_a,port_b,enable_a,enable_b,done,accept,serial);
    reg [263:0] x,y;
    reg [329:0] pattern;
    integer f,i,n,slot,cut,glitch,ok,ndone,yes;
    reg [62:0] want;
    task tick;
        begin #10;clk=1;#7;clk=0;#3;end
    endtask
    task quiet;
        begin if({done,accept,serial}!==0)$fatal(1,"early/stale output frame %d step %d",i,slot);end
    endtask
    task result;
        begin
            if(cut>=0)quiet;
            else if(done!==1 || accept!==(ok==1) || serial!==want)
                $fatal(1,"frame %d, step %d, got %d %d %h wanted %d %h",i,slot,done,accept,serial,ok,want);
        end
    endtask
    initial begin
        f=$fopen("frames.txt","r");if(!f)$fatal(1,"frames.txt");
        n=0;ndone=0;yes=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %d %d %d %h",i,x,y,pattern,cut,glitch,ok,want)==8)begin
                if(n!=i)$fatal(1,"case order");
                run=0;tick;quiet;run=1;
                for(slot=0;slot<33;slot=slot+1)begin
                    port_a=x[7:0];port_b=y[7:0];
                    {enable_b,enable_a}=pattern[9:0];
                    if(slot==glitch)begin
                        // Deliberately alter one lane only between clocks.
                        #1;enable_a[4]=~enable_a[4];enable_b[4]=~enable_b[4];
                        #3;{enable_b,enable_a}=pattern[9:0];
                    end
                    if(slot==cut)begin run=0;#3;quiet;end
                    tick;
                    if(slot==cut)run=1;
                    if(slot<32)quiet;
                    else result;
                    x=x>>8;y=y>>8;pattern=pattern>>10;
                end
                ndone=ndone+done;yes=yes+accept;
                $display("F %0d %0d %0d %016h",i,done,accept,serial);
                port_a=255;port_b=0;enable_a=0;enable_b=0;tick;
                // Reset at the very first slot leaves 32 fresh samples.
                // This extra tick is sample 33 of that new, invalid frame.
                if(cut==0)begin
                    if({done,accept,serial}!=={1'b1,64'b0})$fatal(1,"wrong restart verdict");
                end else result;
                n=n+1;
            end
        end
        $display("PASS frames %0d complete %0d accepted %0d",n,ndone,yes);
        $finish;
    end
endmodule
