// Bounded binary32-format unit. Normal inputs 2^-16 <= |x| < 128 and signed zero.
// Products are exact in units of 2^-78. Add before or after the only rounding
// step as selected by the instruction. Unsupported operands trap. No NaN/Inf.
module ember_math(
    input wire [1:0] op, // 0 multiply, 1 add, 2 fused multiply-add
    input wire [31:0] a,b,c,
    output reg [31:0] result,
    output wire fault
);
    function automatic good(input [31:0] x);
        good=(x[30:0]==0 || (x[30:23]>=111 && x[30:23]<=133));
    endfunction
    assign fault=!good(a)||!good(b)||(op==2&&!good(c))||op==3;
    wire [31:0] factor=(op==1)?32'h3f800000:b;
    wire [31:0] addend=(op==1)?b:((op==2)?c:32'd0);
    wire [47:0] product={1'b1,a[22:0]}*{1'b1,factor[22:0]};
    reg [95:0] x,y,mag,small_bits;
    reg [24:0] mantissa;
    reg negative,guard,sticky;
    integer i,top,shift,power;
    always @* begin
        x=0;y=0;
        if(a[30:0]!=0 && factor[30:0]!=0)
            x={48'b0,product}<<((a[30:23]-8'd111)+(factor[30:23]-8'd111));
        if(addend[30:0]!=0)
            y={72'b0,1'b1,addend[22:0]}<<(addend[30:23]-8'd72);
        if((a[31]^factor[31])==addend[31])begin
            mag=x+y;negative=addend[31];
        end else if(x>=y)begin
            mag=x-y;negative=a[31]^factor[31];
        end else begin
            mag=y-x;negative=addend[31];
        end
        top=0;
        for(i=0;i<96;i=i+1)if(mag[i])top=i;
        power=top+49; // top - 78 + 127
        guard=0;sticky=0;small_bits=0;shift=0;mantissa=0;
        if(top>23)begin
            shift=top-23;
            mantissa=mag>>shift;
            guard=mag[shift-1];
            small_bits=mag & ((96'd1<<(shift-1))-1'b1);
            sticky=|small_bits;
            if(guard && (sticky || mantissa[0]))mantissa=mantissa+1'b1;
            if(mantissa[24])begin
                mantissa=mantissa>>1;power=power+1;
            end
        end else mantissa=mag<<(23-top);
        if(fault || mag==0)result=0; // zeros canonicalized to +0
        else result={negative,power[7:0],mantissa[22:0]};
    end
endmodule
