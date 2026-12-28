// All words and all request tags, including reserved and exhausted slots.
module recovery_check(input wire [15:0] before_word,input wire [12:0] request,output wire bad);
    wire valid,spending;wire [15:0] after_word;
    seat_rule rule(before_word,2'd2,1'b0,3'd0,2'd0,1'b1,1'b0,request,valid,after_word,spending);
    wire [12:0] recovered={2'd2,after_word[11:10],after_word[15:12],1'b0,after_word[4:1]};
    wire [15:0] preceding={after_word[15:5],after_word[4:1]-4'd1,1'b1};
    assign bad=spending && (!valid || recovered!=request || preceding!=before_word ||
                            after_word!=before_word+16'd1);
endmodule
