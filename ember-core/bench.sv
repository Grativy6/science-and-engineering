module core_tb;
    reg clk=0,reset_n=0,running_dot=1;
    reg [15:0] rom[0:255];
    reg [31:0] mem[0:511],sums[0:135],products[0:135];
    wire [7:0] pc;
    wire [8:0] address;
    wire [15:0] instruction=rom[pc];
    wire [31:0] load_data=mem[address];
    wire [31:0] store_data,accumulator;
    wire write_en,halted,trap;
    ember_core dut(.*);
    integer i,n,fused,cnt,steps,writes,loads,reverse;
    reg [3:0] op;
    task cycle;
        begin
            #1;op=instruction[15:12];
            if(reset_n && write_en)begin
                if(address!==2*n || writes!=0 || store_data!==sums[n-1]) $fatal(1,"bad store");
                mem[address]<=store_data;writes=writes+1;
            end
            if(running_dot&&reset_n&&op==2)begin
                if(address!==(loads/2+n*(loads%2))) $fatal(1,"read order");
                loads=loads+1;
            end
            clk=1;#1;clk=0;#1;
        end
    endtask
    task boot;
        begin reset_n=0;cycle();reset_n=1;end
    endtask
    initial begin
        if(!$value$plusargs("N=%d",n)||!$value$plusargs("FUSED=%d",fused)||
           !$value$plusargs("REV=%d",reverse)) $fatal(1,"arguments");
        $readmemh("rom.mem",rom);$readmemh("data.mem",mem);
        $readmemh("expected.mem",sums);$readmemh("mul.mem",products);
        cnt=0;steps=0;writes=0;loads=0;boot();
        while(!halted && steps<1500)begin
            cycle();steps=steps+1;
            if(trap || dut.r[0]!==0)$fatal(1,"trap or r0 at %d",pc);
            if(op==6 && dut.r[7]!==products[cnt])$fatal(1,"product %d",cnt);
            if(op==7||op==8)begin
                if(accumulator!==sums[cnt])$fatal(1,"term %d got %h want %h",cnt,accumulator,sums[cnt]);
                cnt=cnt+1;
            end
        end
        if(cnt!=n||!halted||writes!=1||loads!=2*n||steps!=6+(7-fused)*n||mem[2*n]!==sums[n-1])
            $fatal(1,"program count");
        $display("PASS N=%0d REV=%0d FUSED=%0d accumulator=%08h steps=%0d",n,reverse,fused,accumulator,steps);
        // Invalid opcode, unmapped negative address and unsupported arithmetic operand.
        running_dot=0;
        rom[0]=16'hf000;boot();cycle();if(!trap||!halted)$fatal(1,"opcode");
        rom[0]=16'h203f;boot();cycle();if(!trap||!halted)$fatal(1,"range");
        rom[0]=16'h1201;rom[1]=16'h6040;boot();cycle();cycle();
        if(!trap||!halted||writes!=1)$fatal(1,"operand guard");
        $finish;
    end
endmodule

module math_tb;
    reg [1:0] op;
    reg [31:0] a,b,c;
    wire [31:0] result;
    wire fault;
    reg [31:0] wanted;
    integer fd,n,k,fail;
    ember_math unit(.*);
    initial begin
        fd=$fopen("alu.txt","r");if(!fd)$fatal(1,"ALU vectors");n=0;
        while(!$feof(fd))begin
            k=$fscanf(fd,"%d %h %h %h %h %d\n",op,a,b,c,wanted,fail);
            if(k!=6)$fatal(1,"vector");
            #1;
            if(fault!==fail[0] || (!fail && result!==wanted))
                $fatal(1,"vector %d got %h fault %d wanted %h",n,result,fault,wanted);
            n=n+1;
        end
        $display("PASS %0d arithmetic and guard vectors",n);
        $finish;
    end
endmodule
