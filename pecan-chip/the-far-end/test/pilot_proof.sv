// Fresh source choices each tick, freely chosen bytes until the quiet
// slots, both valid zeros in the seven probe slots. Sources may change
// selection on every tick. A post-switch crossing at any probe must win.
module probes(input wire clk,side,input wire [7:0] u,v,
              input wire [4:0] mask,output wire bad);
    reg [5:0] k=0;
    wire run=k!=0;
    wire probe=k>=26 && k<=32;
    wire [7:0] x=probe?0:u, y=probe?0:v;
    wire [7:0] a,b,launch,arrived;
    pilot_launch out(clk,run,x,y,a,b);
    wire [4:0] ea={5{!side}},eb={5{side}};
    five_join last(a,b,ea,eb,launch);
    assign arrived=(launch & ~{3'b0,mask})|((side?a:b)&{3'b0,mask});
    reg hit;
    always @(posedge clk)begin
        k<=k+1;
        if(!run)hit<=0;
        else if(probe && |mask)hit<=1;
    end
    wire done,yes;
    wire [62:0] serial;
    pilot_reader rx(clk,run,x,y,ea,eb,arrived,done,yes,serial);
    assign bad=run && (done!=(k>=34) || ((hit || k<34) && (yes || |serial)));
endmodule

// No crossing. Pilot transmit and receive must cancel to the earlier
// unmodified reading even on malformed source data, including statuses.
module pilot_clean(input wire clk,side,input wire [7:0] x,y,output wire bad);
    reg [5:0] k=0;
    wire run=k!=0;
    always @(posedge clk)k<=k+1;
    wire [7:0] a,b;
    pilot_launch out(clk,run,x,y,a,b);
    wire [64:0] result,gold;
    every_reader original(clk,run,side?y:x,gold[64],gold[63],gold[62:0]);
    pilot_reader rx(clk,run,x,y,{5{!side}},{5{side}},side?b:a,result[64],result[63],result[62:0]);
    assign bad=run && (result!=gold);
endmodule
