    // Leading bit first. Subsequent digits consume two dividend bits.
    // rem < span implies shifted < 4*span. All comparisons are unsigned.
    wire leading=count==0;
    wire [10:0] shifted=leading ? {1'b0,rem,quot[32]} : {rem,quot[32:31]};
    wire [10:0] d1={2'b0,winner.span};
    wire [10:0] d2={1'b0,winner.span,1'b0};
    wire [10:0] d3=d1+d2;
    wire [1:0] digit=shifted>=d3 ? 3 : shifted>=d2 ? 2 : shifted>=d1 ? 1 : 0;
    wire [10:0] reduced=shifted-(digit==3?d3:digit==2?d2:digit==1?d1:11'd0);
