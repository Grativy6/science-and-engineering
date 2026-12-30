// Ideal synchronous reader. An independent sampler presents the indicated
// pixel of the held panel at each active edge. The center edge reads press.
module edge_check(
    input wire clk,reset_n,begin_scan,stop,valid,light,press,
    input wire [2:0] expected,
    output reg busy,done,output wire request_pixel,output reg [14:0] index,
    output wire complete,reported_match
);
    reg [2:0] step,target;
    reg [5:0] captured,mask;
    reg cancelled;
    reg [2:0] site;
    always @* case(step)
        0:begin index=16701;site=5;end
        1:begin index=9247;site=2;end
        2:begin index=9253;site=0;end
        3:begin index=0;site=0;end // press, no pixel
        4:begin index=10408;site=1;end
        5:begin index=10455;site=3;end
        default:begin index=13824;site=4;end
    endcase
    wire all_seen,match;
    receipt monitor(.wanted(target),.present(mask),.light(captured),.possible(),
        .complete(all_seen),.conflict(),.different(),.unique_match(match),.pending(),.invalid());
    assign request_pixel=busy && step!=3;
    assign complete=reset_n && done && !cancelled && !stop && all_seen;
    assign reported_match=complete && match;
    always @(posedge clk)begin
        if(!reset_n)begin
            captured<=0;mask<=0;target<=0;busy<=0;done<=0;cancelled<=0;step<=0;
        end else if(busy)begin
            if(stop || begin_scan || (press!=(step==3)))cancelled<=1;
            if(step!=3)begin captured[site]<=light;mask[site]<=valid;end
            if(step==6)begin busy<=0;done<=1;end
            else step<=step+1'b1;
        end else if(begin_scan)begin
            target<=expected;busy<=1;done<=0;step<=0;mask<=0;captured<=0;cancelled<=stop || press;
        end else if(stop)cancelled<=1;
    end
endmodule
