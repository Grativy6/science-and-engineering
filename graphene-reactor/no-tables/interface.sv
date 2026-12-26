// Test fixture only. The expected ranges come from the Python specification.
module fixture;
    reg clk=0, reset_n=1, fv=0, sv=0;
    reg [21:0] first;
    reg [22:0] second;
    wire fr, sr, rv, middle;
    five_bit dut(clk,reset_n,fv,first,sv,second,fr,sr,rv,middle);
    integer start_code[0:31];
    integer expected[0:30];
    integer file, count, i, calls, ix;

    task step;
        begin
            #2;clk=1;#2;clk=0;#1;
        end
    endtask
    task require_idle;
        begin
            if ({fr,sr,rv,middle}!==4'b1000 || dut.saved!==31)
                $fatal(1,"idle failed");
        end
    endtask
    task one(input integer x, input integer groupid, input integer y, input integer label);
        begin
            first=x; second=y; fv=1;sv=1;#1;
            // Simultaneous requests while idle. Only the first is accepted.
            require_idle();
            step();
            sv=0; first=~x; second=~y;#1;
            // Change the first input and keep it valid while waiting.
            repeat(3) begin
                if({fr,sr,rv,middle}!==4'b0100 || dut.saved!==groupid[4:0]) $fatal(1,"lost state %0d",groupid);
                step();
            end
            second=y; sv=1;#1;
            if({fr,sr,rv}!==3'b011 || middle!==label[0]) $fatal(1,"cutoff %0d",groupid);
            step();
            fv=0;sv=0;#1;require_idle();
            calls=calls+1;
        end
    endtask

    initial begin
        file=$fopen("ranges.txt","r");
        if(!file) $fatal(1,"ranges missing");
        for(i=0;i<31;i=i+1)begin
            count=$fscanf(file,"%d %d\n",start_code[i],expected[i]);
            if(count!=2) $fatal(1,"bad range");
        end
        $fclose(file);start_code[31]=4194304;calls=0;
        #1;reset_n=0;sv=1;fv=1;first=0;second=8388607;#1;
        if({fr,sr,rv,middle}!==0 || dut.saved!==31) $fatal(1,"boot");
        step();fv=0;reset_n=1;#1;
        step();require_idle();sv=0;
        for(i=0;i<31;i=i+1)begin
            for(ix=0;ix<2;ix=ix+1)begin
                one(start_code[i+ix]-ix,i,expected[i],1);
                if(expected[i]>0) one(start_code[i+ix]-ix,i,expected[i]-1,0);
            end
            // Asynchronous reset during each saved state cancels the pair.
            first=start_code[i];fv=1;sv=0;step();
            if(dut.saved!==i[4:0]) $fatal(1,"capture");
            reset_n=0;sv=1;second=8388607;#1;
            if({fr,sr,rv,middle}!==0 || dut.saved!==31) $fatal(1,"reset");
            fv=0;reset_n=1;#1;step();require_idle();sv=0;
        end
        if(calls!=122) $fatal(1,"coverage");
        $display("PASS %0d transactions with stalls and simultaneous offers, all 31 mid-pair resets, second while idle ignored",calls);
        $finish;
    end
endmodule
