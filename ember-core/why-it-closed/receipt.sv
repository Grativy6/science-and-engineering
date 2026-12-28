// Local receipt format. Requires a fresh, separately provisioned slot.
// raw_cmd 1..4 are Until Heard's RESERVE, SIGN, DROP and RETURN commands.
// raw_a is the old control view. Only an exact pair can stand in for FF.
module receipt(
    input wire clk, up, cancel_event, end_event, launched, take,
    input wire [7:0] w,a,
    input wire [2:0] raw_cmd,
    output wire [7:0] raw_a, target,
    output wire [2:0] cmd,
    output wire [3:0] reason,
    output wire present, malformed
);
    localparam [1:0] STOP=0, ANSWER=1, NO_DATA=2, LOST=3;
    reg [1:0] observed;
    reg neutral, collecting;
    wire [3:0] lane = a[7:4] | a[3:0];
    wire single = (lane==1 || lane==2 || lane==4 || lane==8);
    wire complete = single && (a[7:4]==a[3:0]);
    assign malformed = (a!=0 && !single);
    assign raw_a = a==0 ? 8'h00 : complete ? 8'hff : 8'h01;
    wire [3:0] chosen = a==0 ? (4'b0001 << observed) : lane;
    wire pickup = present && neutral && take;
    assign present = up && w==0 && single;
    assign reason = present ? lane : 4'b0000;
    assign cmd = (!up || malformed) ? 0 :
                 raw_cmd==4 && !(collecting || pickup) ? 0 : raw_cmd;
    assign target = cmd==1 ? 8'hff : cmd==2 ? {chosen,chosen} : 8'h00;

    always @(posedge clk or negedge up) begin
        if (!up) begin
            observed<=LOST;
            neutral<=0;
            collecting<=0;
        end else begin
            // A completed decision outranks a later withdrawal. A live veto
            // at the decision itself prevents that decision in the reader.
            if (end_event) observed<=launched ? ANSWER : NO_DATA;
            else if (cancel_event) observed<=STOP;
            else if (raw_cmd==1) observed<=LOST;
            if (!present) begin neutral<=0; collecting<=0; end
            else begin
                if (!take) neutral<=1;
                if (pickup) collecting<=1;
            end
        end
    end
endmodule
