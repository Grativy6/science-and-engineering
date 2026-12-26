// New qualifier in front of the earlier grant_step. One fixed D9 slot G1.
// Trusted inputs represent verifier decisions, never raw host bits. 'present'
// is the only request-side strobe. Keep the checked offer fixed until retire.
// Both nonvolatile bytes have an external truthful completion/readback barrier.
module ticket_bridge(
    input wire clk, reset_n, present,
    input wire origin_ok, current_load, ticket_bound, owner_match,
    input wire panel_active, rail_ok,
    input wire [7:0] journal, seal,
    input wire journal_done,
    output wire write_journal, write_seal, start_event,
    output wire [1:0] state_out
);
    localparam IDLE=0, CLAIM=1, DISPATCH=2;
    reg [1:0] state, gate;
    reg cancelled;
    wire [1:0] next_gate;
    wire live=reset_n && rail_ok;
    wire valid=origin_ok && current_load && ticket_bound && owner_match;
    wire ready=live && valid && panel_active;
    wire fire=ready && state==DISPATCH && journal==0;
    assign write_journal=live && state==CLAIM;
    assign state_out=state;

    // The only electrical route to a new effect passes the human panel.
    // Losing qualification aborts a pending permit. Gate and journal survive
    // independently in the fixture. Restart never reconstructs DISPATCH.
    grant_step lamp(gate,panel_active,fire,live,valid,1'b1,seal,
                    next_gate,write_seal,start_event);
    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin state<=IDLE;gate<=0;cancelled<=0;end
        else if(!rail_ok) begin state<=IDLE;gate<=0;cancelled<=0;end
        else begin
            gate<=next_gate;
            case(state)
                IDLE: if (present && ready && journal==255 && seal==255 && gate==0)
                          begin state<=CLAIM;cancelled<=0;end
                CLAIM: begin
                    if(!ready) cancelled<=1;
                    if(journal_done) state<=(ready && !cancelled) ? DISPATCH : IDLE;
                end
                default: state<=IDLE;
            endcase
        end
    end
endmodule
