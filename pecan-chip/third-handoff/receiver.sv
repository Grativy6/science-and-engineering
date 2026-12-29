// A separate observer for fixed windows. No selector or speaker IDs in this input.
// Start with a clear edge. Sample exactly 32 digits. Read after the last edge.
// The caller separately checks the source framing, contention and permissions.
module third_reader(
    input wire clk, clear, sample, input wire [3:0] digit,
    output wire complete, accepted, output wire [62:0] serial
);
    reg [4:0] index;
    reg [63:0] word;
    reg reject,finished;
    wire [7:0] expected;
    fold_byte check(word,expected);
    assign complete=finished;
    assign accepted=finished && !reject;
    assign serial=accepted ? word[63:1] : 0;
    always @(posedge clk)begin
        if(clear)begin index<=0;reject<=0;finished<=0;end
        else if(sample && !finished)begin
            if(!index[4])begin
                word<={word[59:0],digit};
                if(index==15 && ^{word[59:0],digit})reject<=1;
            end else begin
                if(digit!=expected[7:4])reject<=1;
                word<={word[59:0],word[63:60]};
            end
            if(index==31)finished<=1;
            index<=index+1'b1;
        end
    end
endmodule
