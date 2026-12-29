// Anyone Else?  Bench-only observation logic. A source supplies an
// isolated local nibble. Combining the digital copies is a simulation.
// Never connect two normal driven PECAN outputs to one another.
module witness(
    input wire clk,clear,sample,here,
    input wire [3:0] mine,heard,
    output reg disagreed,
    output wire partial_frame
);
    reg present,absent;
    always @(posedge clk)begin
        if(clear)begin present<=0;absent<=0;disagreed<=0;end
        else if(sample)begin
            if(here)begin
                present<=1;
                if(mine!=heard)disagreed<=1;
            end else absent<=1;
        end
    end
    // Independent port observer stays powered even if the source leaves.
    assign partial_frame=present && absent;
endmodule

// Receiver only sees the combined word, in the original high-first order.
// A separate fixture supplies the 32 sample strobes and a frame reset.
// Marking a name as well-formed does not authorize an action.
module name_reader(
    input wire clk,clear,sample,
    input wire [3:0] heard,
    output reg done,
    output wire balanced,legal,ordinary
);
    reg [4:0] index;
    reg [6:0] weight,check;
    reg seen_zero,seen_one;
    wire [2:0] add={2'b0,heard[0]}+{2'b0,heard[1]}+
                   {2'b0,heard[2]}+{2'b0,heard[3]};
    // Absolute index 0 is the LEAST significant bit. Each nibble has
    // one 5-bit group address and four two-bit positions 00..11.
    wire [6:0] delta={(^heard ? ~index:5'b0),heard[3]^heard[2],heard[3]^heard[1]};
    always @(posedge clk)begin
        if(clear)begin
            index<=0;weight<=0;check<=0;done<=0;seen_zero<=0;seen_one<=0;
        end else if(sample && !done)begin
            weight<=weight+add;
            check<=check^delta;
            if(heard!=0)seen_one<=1;
            if(heard!=15)seen_zero<=1;
            if(index==31)done<=1;
            index<=index+1'b1;
        end
    end
    // A count of 128 wraps to zero. Only 64 can give 64 in this frame.
    assign balanced=done && weight==64;
    assign legal=balanced && check==0;
    assign ordinary=done && seen_zero && seen_one;
endmodule

module desk(
    input wire clk,clear,sample,l_present,r_present,
    input wire [3:0] left,right,
    output wire [3:0] heard,
    output wire done,ordinary,balanced,legal,different,changed,
    output wire same_fixed,same_complete
);
    // An absent source contributes F. A zero dominates in each lane.
    assign heard=(l_present?left:4'hf)&(r_present?right:4'hf);
    wire a,b,c,d;
    witness w0(clk,clear,sample,l_present,left,heard,a,b);
    witness w1(clk,clear,sample,r_present,right,heard,c,d);
    name_reader reader(clk,clear,sample,heard,done,balanced,legal,ordinary);
    assign different=a|c;
    assign changed=b|d;
    assign same_fixed=ordinary && !different;
    assign same_complete=ordinary && !(different || changed);
endmodule
