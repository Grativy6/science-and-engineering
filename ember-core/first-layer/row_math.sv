// Normal finite binary32 subset. +0 for either zero. No flush-to-zero:
// subnormal operands, out-of-range results and nonfinites raise fault.
module row_round(
    input wire [63:0] mag, input wire negative,
    input wire signed [10:0] base, // exponent of bit zero
    output reg [31:0] y, output reg fault
);
    reg [63:0] n;
    reg [24:0] m;
    integer exponent;
    always @* begin
        n=mag;
        exponent=$signed(base)+190;
        if(n[63:32]==0) begin n=n<<32;exponent=exponent-32;end
        if(n[63:48]==0) begin n=n<<16;exponent=exponent-16;end
        if(n[63:56]==0) begin n=n<<8;exponent=exponent-8;end
        if(n[63:60]==0) begin n=n<<4;exponent=exponent-4;end
        if(n[63:62]==0) begin n=n<<2;exponent=exponent-2;end
        if(!n[63]) begin n=n<<1;exponent=exponent-1;end
        m={1'b0,n[63:40]};
        if(n[39]&&(n[40]||(|n[38:0])))m=m+1'b1;
        if(m[24])begin m=m>>1;exponent=exponent+1;end
        fault=mag!=0&&(exponent<=0 || exponent>=255);
        y=(fault||mag==0)?32'd0:{negative,exponent[7:0],m[22:0]};
    end
endmodule

module row_mac(input wire [31:0] a,b,c,
               output wire [31:0] y, output wire fault);
    function automatic bad(input [31:0] x);
        bad=(&x[30:23]) || (x[30:23]==0 && x[22:0]!=0);
    endfunction
    function automatic [63:0] align_jam(input [63:0] v,input integer distance);
        reg [63:0] q;
        begin
            q=v>>distance;
            if(distance>=64)align_jam={63'd0,|v};
            else align_jam=q | {63'd0,((q<<distance)!=v)};
        end
    endfunction
    wire ps=a[31]^b[31];
    wire [47:0] product={1'b1,a[22:0]}*{1'b1,b[22:0]};
    wire pzero=(a[30:0]==0 || b[30:0]==0);
    wire czero=(c[30:0]==0);
    integer pe,ce,hi;
    reg [63:0] p,u,mag;
    reg neg;
    reg signed [10:0] base;
    always @* begin
        pe=a[30:23]+b[30:23]-254;
        ce=c[30:23]-127;
        hi=pzero ? ce : (czero||pe>=ce ? pe:ce);
        p=pzero?0:align_jam({8'b0,product,8'b0},hi-pe);
        u=czero?0:align_jam({9'b0,1'b1,c[22:0],31'b0},hi-ce);
        base=hi-54;
        if(ps==c[31])begin mag=p+u;neg=ps;end
        else if(p>=u)begin mag=p-u;neg=ps;end
        else begin mag=u-p;neg=c[31];end
    end
    wire error;
    row_round rnd(mag,neg,base,y,error);
    assign fault=bad(a)||bad(b)||bad(c)||error;
endmodule

// One read-only table of the falling logistic tail. External port supplies
// adjacent 49-bit Q48 values. tanh(x)=sign(x)*(1-2*tail(2*abs(x))).
module row_curve(input wire [31:0] arg,input wire hyper,
    output wire [17:0] index_q,input wire [48:0] q0,q1,
    output wire [31:0] y,output wire fault);
    integer e;
    reg [63:0] t;
    always @* begin
        e=arg[30:23]-127+hyper;
        if(arg[30:0]==0)t=0;
        else if(e>=5)t=64'd32<<40;
        else if(e>=-17)t={40'b0,1'b1,arg[22:0]}<<(e+17);
        else t={40'b0,1'b1,arg[22:0]}>>(-e-17);
    end
    assign index_q=t[45:28];
    wire [76:0] weighted=(q0-q1)*t[27:0];
    wire [48:0] delta=weighted[76:28]+weighted[27];
    wire [48:0] tail=index_q==131072?0:q0-delta;
    wire [48:0] val=hyper?((49'd1<<48)-(tail<<1)):
                   (arg[31]?tail:((49'd1<<48)-tail));
    wire round_error;
    row_round rnd({15'b0,val},hyper&&arg[31],-11'sd48,y,round_error);
    assign fault=round_error||(&arg[30:23])||(arg[30:23]==0&&arg[22:0]!=0);
endmodule
