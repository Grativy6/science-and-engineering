// Scan-only companion. Raise run on the first sample (sender step 144).
// Supply 25 samples, 7 idle ticks and the final status. A low run clears
// the result and all progress. No source labels or selection wires enter.
module every_reader(
    input wire clk,run, input wire [7:0] bus,
    output reg done, output wire accept, output wire [62:0] serial
);
    reg [5:0] index;
    reg [64:0] history;
    reg [62:0] candidate;
    reg bad;
    wire [4:0] prediction;
    next_mark check(history,prediction);
    wire [64:0] appended={history[59:0],bus[4:0]};
    always @(posedge clk or negedge run) begin
        if(!run)begin
            index<=0; done<=0; bad<=0;
        end else if(!done)begin
            index<=index+1'b1;
            if(index<25)begin
                // The first 13 shifts replace every history bit before use.
                history<=appended;
                if(|bus[7:5])bad<=1;
                if(index==12)begin
                    candidate<=appended[63:1];
                    if(appended[64] || ^appended[63:0])bad<=1;
                end
                if(index>=13 && prediction!=bus[4:0])bad<=1;
            end else if(index<32)begin
                if(bus!=0)bad<=1;
            end else begin
                if(bus!=8'h20)bad<=1;
                done<=1;
            end
        end
    end
    assign accept=run && done && !bad;
    assign serial=accept ? candidate : 63'd0;
endmodule
