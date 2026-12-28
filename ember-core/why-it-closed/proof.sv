// Arbitrary original label, delivered bits, repeated repair and erase masks.
// Only the presented register boundary matters. No assumption about old
// volatile state, except that reset is released at this observation.
module property_check(input wire clk, input wire [1:0] original,
                      input wire [7:0] installed,more,erase,
                      input wire [7:0] arbitrary,input wire take,
                      output wire bad);
    wire [3:0] lane=4'b0001<<original;
    wire [7:0] pair={lane,lane};
    wire [7:0] left=pair & installed;
    wire [7:0] v1,v2,goal;
    wire [2:0] cmd;
    wire p1,p2,p3,b1,b2,b3;
    wire [3:0] label1,label2,label3;
    // A stalled or interrupted SIGN while the sender still holds W.
    receipt fill(.clk(clk),.up(1'b1),.cancel_event(1'b0),.end_event(1'b0),.launched(1'b0),
        .take(take),.w(8'hff),.a(left),.raw_cmd(3'd2),.raw_a(v1),.target(goal),.cmd(cmd),
        .reason(label1),.present(p1),.malformed(b1));
    wire [7:0] after=(left | (goal & more)) & ~erase;
    // Stronger than the protocol, which only permits clearing after a full pair.
    receipt readback(.clk(clk),.up(1'b1),.cancel_event(1'b0),.end_event(1'b0),.launched(1'b0),
        .take(take),.w(8'd0),.a(after),.raw_cmd(3'd0),.raw_a(v2),.target(),.cmd(),
        .reason(label2),.present(p2),.malformed(b2));
    receipt mixed(.clk(clk),.up(1'b1),.cancel_event(1'b0),.end_event(1'b0),.launched(1'b0),
        .take(take),.w(8'd0),.a(arbitrary),.raw_cmd(3'd4),.raw_a(),.target(),.cmd(),
        .reason(label3),.present(p3),.malformed(b3));
    wire [3:0] union_bits=arbitrary[7:4]|arbitrary[3:0];
    wire conflict=|(union_bits & (union_bits-4'd1));
    wire recovered=left==0 || (goal==pair && cmd==2 && !b2 &&
          (after==0 ? !p2 && label2==0 : p2 && label2==lane));
    assign bad=p1 || |label1 || b1 || ((v1==255)!=(left==pair)) ||
           !recovered || b3!=conflict || (conflict && (p3 || |label3));
endmodule
