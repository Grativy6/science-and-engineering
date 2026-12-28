// Owner-side interpretation of an immutable, single-use G1 blink slot.
// Keep off the permission path. This circuit never programs the cells.
// Valid histories 0,2,6,7 for A and 0,8,24,25 for B, read with <=1 bit error.
// Output bits are possibilities. A recipient is reported only if unanimous.
module ink_read(
    input wire [4:0] raw,
    output wire [1:0] recipient,
    output wire unmoved,partial,complete,impossible
);
    function automatic close_to(input [4:0] received,code);
        reg [4:0] delta;
        begin
            delta=received^code;
            close_to=(delta & (delta-5'd1))==0;
        end
    endfunction
    wire started_a=close_to(raw,5'd2) || close_to(raw,5'd6);
    wire started_b=close_to(raw,5'd8) || close_to(raw,5'd24);
    wire final_a=close_to(raw,5'd7),final_b=close_to(raw,5'd25);
    wire a=started_a || final_a;
    wire b=started_b || final_b;
    assign unmoved=close_to(raw,0);
    assign partial=started_a || started_b;
    assign complete=final_a || final_b;
    assign impossible=!unmoved && !a && !b;
    assign recipient={!unmoved && b && !a,!unmoved && a && !b};
endmodule

module ink_who(input wire [4:0] raw,output wire [1:0] recipient);
    ink_read reader(.raw(raw),.recipient(recipient),.unmoved(),.partial(),.complete(),.impossible());
endmodule
