// Read an already displayed surface, with a trusted reference at the same address.
// Standalone diagnostic. Nothing here drives the key prompt or a lamp.
module scan(
    input wire clk,reset_n,start,stop,
    input wire [6:0] start_row,
    input wire valid,sensed,expected,
    output reg [7:0] x, output reg [6:0] y,
    output reg active,done,missing,mismatch,cancelled,
    output wire complete,agree
);
    reg [6:0] origin;
    wire [6:0] next_y=y+7'd1;
    assign complete=done && !missing && !cancelled;
    assign agree=complete && !mismatch && reset_n && !stop;
    always @(posedge clk) begin
        if(!reset_n)begin
            active<=0; done<=0; cancelled<=0; missing<=0; mismatch<=0;
            x<=0; y<=0; origin<=0;
        end else if(active)begin
            if(stop || start)begin
                cancelled<=1;done<=1;active<=0;
            end else begin
                if(!valid)missing<=1;
                if(valid && sensed!=expected)mismatch<=1;
                if(x==191)begin
                    x<=0; y<=next_y;
                    if(next_y==origin)begin done<=1;active<=0;end
                end else x<=x+1'b1;
            end
        end else if(start)begin
            x<=0;y<=start_row;origin<=start_row;
            done<=stop;active<=!stop;cancelled<=stop;missing<=0;mismatch<=0;
        end else if(stop)cancelled<=1;
    end
endmodule
