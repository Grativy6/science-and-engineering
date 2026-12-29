// Two arbitrary paired words, one source per four-bit digit.
// Test a necessary format condition, even without assuming even parity.
// Pick bit 0 controls the FIRST (most significant) digit.
module seam(input wire [63:0] x,y,input wire [31:0] pick,
            output wire bad,third,output wire [127:0] heard);
    wire [127:0] a={x,~x},b={y,~y};
    wire [5:0] moves[0:31];
    assign moves[0]=0;
    genvar j;
    generate for(j=0;j<32;j=j+1)begin: join_words
        assign heard[127-4*j-:4]=pick[j]?a[127-4*j-:4]:b[127-4*j-:4];
        if(j>0)assign moves[j]=moves[j-1]+(pick[j]^pick[j-1]);
    end endgenerate
    wire another=heard[127:64]==~heard[63:0] && heard!=a && heard!=b;
    assign bad=another && moves[31]<=2;
    assign third=another && moves[31]==3 && !(^x) && !(^y) && !(^heard[127:64]);
endmodule
