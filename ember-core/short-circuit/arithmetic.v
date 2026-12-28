// Exact reciprocal for constant denominators. Combinational fallback for the integer division and remainder cells.
// Consume one numerator bit in each unrolled stage. The carry bit of
// trial-denominator is 1 exactly on underflow for a nonzero denominator.
(* techmap_celltype = "$div $mod" *)
module narrow_div(A, B, Y);
    parameter A_WIDTH=1, B_WIDTH=1, Y_WIDTH=1;
    parameter A_SIGNED=0, B_SIGNED=0;
    parameter _TECHMAP_CELLTYPE_="";
    parameter [B_WIDTH-1:0] _TECHMAP_CONSTMSK_B_=0;
    parameter [B_WIDTH-1:0] _TECHMAP_CONSTVAL_B_=0;
    input [A_WIDTH-1:0] A;
    input [B_WIDTH-1:0] B;
    output [Y_WIDTH-1:0] Y;
    wire neg_a=A_SIGNED && A[A_WIDTH-1];
    wire neg_b=B_SIGNED && B[B_WIDTH-1];
    wire [A_WIDTH-1:0] a_mag=neg_a ? -A : A;
    wire [B_WIDTH-1:0] b_mag=neg_b ? -B : B;
    localparam [B_WIDTH-1:0] D = (B_SIGNED && _TECHMAP_CONSTVAL_B_[B_WIDTH-1])
                                    ? -_TECHMAP_CONSTVAL_B_ : _TECHMAP_CONSTVAL_B_;
    wire [Y_WIDTH-1:0] q_mag,r_mag;
    // For 0 <= x < 2^N, ceil(2^P/D) with P=N+ceil(log2(D))
    // overestimates x/D by strictly less than 1/D. The floor is exact.
    if (&_TECHMAP_CONSTMSK_B_ && D!=0) begin: reciprocal
        localparam integer P=A_WIDTH+$clog2(D);
        localparam [A_WIDTH:0] M=((128'd1<<P)+D-1)/D;
        wire [2*A_WIDTH:0] product=a_mag*M;
        wire [A_WIDTH-1:0] whole=product>>P;
        assign q_mag=whole;
        assign r_mag=a_mag-whole*D;
    end else begin: variable
    wire [B_WIDTH*(A_WIDTH+1)-1:0] r;
    wire [A_WIDTH-1:0] q;
    assign r[0+:B_WIDTH]=0;
    genvar t;
    for(t=0;t<A_WIDTH;t=t+1) begin: bitstep
        wire [B_WIDTH:0] trial={r[t*B_WIDTH+:B_WIDTH],a_mag[A_WIDTH-1-t]};
        wire [B_WIDTH:0] diff=trial-{1'b0,b_mag};
        assign q[A_WIDTH-1-t]=!diff[B_WIDTH];
        assign r[(t+1)*B_WIDTH+:B_WIDTH]=diff[B_WIDTH]?trial[B_WIDTH-1:0]:diff[B_WIDTH-1:0];
    end
    assign q_mag=q;
    assign r_mag=r[A_WIDTH*B_WIDTH+:B_WIDTH];
    end
    wire both=A_SIGNED && B_SIGNED;
    if(_TECHMAP_CELLTYPE_=="$div")
        assign Y=both && (neg_a!=neg_b)?-q_mag:q_mag;
    else
        assign Y=both && neg_a?-r_mag:r_mag;
endmodule
