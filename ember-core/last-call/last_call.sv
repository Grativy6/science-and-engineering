// One read after reset. Issue is high only at the first rising sample.
// The trusted source drops it before the first falling sample.
// 'clear_to_sample' is an enable for the existing output flop, never an output.
// current_veto includes same-edge change notices, even if values look unchanged.
module last_call #(parameter integer LAST=865)(
    input wire clk, reset_n, issue, current_veto,
    input wire [6:0] rights,
    output wire clear_to_sample
);
    localparam integer W=$clog2(LAST+1);
    localparam [W-1:0] LIMIT=W'(LAST);
    reg [W-1:0] age;
    reg [6:0] first_rights;
    reg killed_high, killed_low;
    wire first=(age==0);
    wire open=(age<LIMIT);
    wire invalid=current_veto || (!first && rights!=first_rights);

    // The old decision cannot come back, even if two writes cancel.
    always @(negedge clk or negedge reset_n)
        if (!reset_n) killed_low<=0;
        else if (!first && open && (invalid || issue)) killed_low<=1;

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            age<=0; first_rights<=0; killed_high<=0;
        end else if (open) begin
            age<=age+1'b1;
            if (first) first_rights<=rights;
            if (invalid || issue!=first) killed_high<=1;
        end
    end

    // Reading just the two stored flags would be one edge too late.
    assign clear_to_sample = reset_n && age==LIMIT-1'b1 &&
          !issue && !killed_high && !killed_low && !invalid;
endmodule
