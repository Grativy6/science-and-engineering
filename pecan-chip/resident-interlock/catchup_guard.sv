// Hold VERIFY across one more complete reader interval. The controller
// keeps its original card, contacts, deadline and spent grant in place.
// 0 recheck + progress, 1 immediate, 2 delayed old level, 3 plain pair,
// 4 recheck without evidence of a new link frame.
module catchup_guard #(parameter integer STYLE=0)(
    input wire clk,rx_beat,run,reader_step,verify,live,eligible,
    input wire [1:0] scan_phase,
    output wire advance,qualified,waiting,kept,fresh
);
    reg held,first,half,remember;
    // Once per aligned link frame, at the high-A probe. This is a
    // progress observation local to the receiver, not a source receipt.
    always @(posedge rx_beat or negedge run)
        if(!run)half<=0;
        else if(scan_phase==1)half<=!half;
    always @(posedge clk or negedge run)begin
        if(!run)begin held<=0;first<=0;remember<=0;end
        else begin
            held<=verify;
            // No retry on a missed first or second reader opportunity.
            first<=verify && !held && reader_step && eligible && live;
            remember<=half;
        end
    end
    assign waiting=STYLE!=1 && held && verify;
    assign kept=STYLE!=1 && first && waiting;
    assign fresh=STYLE==0 && waiting && (half!=remember);
    wire hold_now=STYLE!=1 && verify && !held;
    assign advance=reader_step && !hold_now;
    assign qualified=!waiting ? live :
        kept && reader_step && (STYLE==2 || (live && (STYLE!=0 || fresh)));
endmodule
