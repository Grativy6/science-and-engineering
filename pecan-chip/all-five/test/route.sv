// All 32 x 32 values against all 4^5 lane states, on RTL and gates.
// Independent oracle processes each pair as an A or B contact.
module route;
    reg [7:0] a,b;
    reg [4:0] ea,eb;
    wire [7:0] result;
    five_join dut(a,b,ea,eb,result);
    integer i,j,m,k,n,valid,choices_a,choices_b;
    reg [7:0] want;
    initial begin
        n=0;valid=0;
        for(m=0;m<1024;m=m+1)begin
            ea=m;eb=m>>5;choices_a=0;choices_b=0;
            for(k=0;k<5;k=k+1)begin
                if(ea[k] && !eb[k])choices_a=choices_a+1;
                if(!ea[k] && eb[k])choices_b=choices_b+1;
            end
            for(i=0;i<32;i=i+1)for(j=0;j<32;j=j+1)begin
                a=i;b=j;#1;
                want=(choices_a==5)?a:(choices_b==5)?b:127;
                if(result!==want)$fatal(1,"route %d %d %d %x %x",i,j,m,result,want);
                n=n+1;
                if(result!=127)valid=valid+1;
            end
        end
        if(n!=1048576 || valid!=2048)$fatal(1,"count");
        $display("PASS route %0d complete values, %0d whole, %0d blocked",n,valid,n-valid);
        $finish;
    end
endmodule
