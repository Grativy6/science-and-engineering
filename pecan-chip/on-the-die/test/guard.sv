// Bounded policy comparison only. The ROM result can be arbitrary.
// Compress verification into two wait cycles; keep the real tag check,
// capture, review, spend, and repeat sequence.
module check(input wire clk,verdict,record_only,already_used,current,confirmed,
    input wire stop,expired,counter_old,input wire early,output wire bad);
    reg [7:0] k=0;
    reg successful;
    always @(posedge clk)if(k==3)successful<=verdict;
    wire reset_n=k!=0,start=k==1;
    wire [31:0] now_seconds=early?999:expired?1120:1017;
    wire [31:0] previous_count=counter_old?4:2;
    wire running,done,trap,signature_ok,review,request,spend,used;
    wire [31:0] ticks,result,low_sp;
    wire [7:0] edge_no;
    local_review chip(.provision(1'b0),.mail_write(1'b0),.lane(7'd0),.payload(0),.*);
    reg lost,consumed;
    wire eligible=!record_only && !already_used && current && confirmed && !stop &&
                  !expired && !early && !counter_old;
    always @(posedge clk)begin
        k<=k+1;
        if(!reset_n)begin lost<=0;consumed<=0;end
        else begin
            if(!eligible)lost<=1;
            if(review)consumed<=1;
        end
    end
    wire wanted=k==135 && successful && eligible && !lost;
    assign bad=reset_n && (spend || (review!=wanted) || (review && consumed) ||
                           (used!=consumed) || (request!=(k==134 || k==140)));
endmodule
