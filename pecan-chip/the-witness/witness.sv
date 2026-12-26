// Combinational transition blocks. They belong on opposite sides of an
// observation boundary. The testbench supplies the two clocks' ordered events,
// maintained panel, primary disconnect, reset, durable barriers and storage.
// start_event is an event for the fixture, never a physical output driver.
module grant_step(
    input wire [1:0] state,           // 0 idle, 1 writing seal, 2 permitted
    input wire active, request, rail_ok, qualified, advance,
    input wire [7:0] seal,
    output reg [1:0] next_state,
    output wire write_seal, start_event
);
    assign write_seal = advance && rail_ok && state==1;
    assign start_event = advance && rail_ok && qualified && active &&
                         state==2 && seal==8'h00;
    always @* begin
        next_state = 0;
        if (rail_ok) begin
            if (!advance) next_state = state;
            else case (state)
                0: if (qualified && active && request && seal==8'hff)
                       next_state = 1;
                1: if (qualified && active) next_state = 2;
                default: next_state = 0;
            endcase
        end
    end
endmodule

module witness_step(
    input wire [2:0] state,           // idle, sample, logic, write, verify
    input wire rail_ok, sensed, advance,
    output reg [2:0] next_state,
    output wire write_proof
);
    assign write_proof = rail_ok && advance && state==3;
    always @* begin
        next_state = 0;
        if (rail_ok) begin
            if (!advance) next_state = state;
            else case(state)
                0: if (sensed) next_state = 1;
                1,2,3: next_state = state+1;
                default: next_state = 0;
            endcase
        end
    end
endmodule
