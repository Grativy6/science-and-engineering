// Bounded safety monitor for the real wrapper, matcher, seat rule and dock.
// Inputs may vary arbitrarily at every sampled edge. The retained word updates
// atomically on acknowledgment. A power cut drops the monitor's live credit too.
module turn_bound(input wire clk,reset_n,end_now,readable,done,valid,halted,trap,
    input wire [8:0] piece,input wire [1:0] command,input wire [20:0] rx_label,
    output wire bad,display);
    reg [15:0] nv=16'h1420;
    wire wr,ready,live,credit,locked,ask;
    wire [3:0] phase;
    wire [15:0] wd;
    wire [20:0] source_label;
    turn_guard device(.clk(clk),.reset_n(reset_n),.command(command),.end_now(end_now),
        .readable(readable),.done(done),.fence(8'd0),.journal(nv),.write_nv(wr),
        .write_data(wd),.ready(ready),.live(live),.credit(credit),.locked(locked),
        .ask(ask),.show_card(display),.source_label(source_label),.phase(phase),
        .rx_label(rx_label),.valid(valid),.halted(halted),.trap(trap),.piece(piece));
    always @(posedge clk)if(wr && done)nv<=wd;

    // Authority budget observed independently of the private frame parser.
    // A panel edge can justify one durable increment. A committed increment
    // can justify one terminal ASK. A quiet end destroys the same budget.
    reg low=0,vote=0,budget=0,owed=0;
    reg [3:0] at_issue=0;
    reg [3:0] last_display=0;
    wire close=live && halted && rx_label==source_label;
    wire approval=low && command==2 && ready && !valid && !halted;
    wire stop=!reset_n || end_now || trap || !readable;
    always @(posedge clk)begin
        low<=reset_n && command==0;
        if(stop)begin vote<=0;budget<=0;owed<=0;end
        else begin
            if(ready && command!=0)begin vote<=approval;budget<=0;owed<=0;end
            if(wr && done)begin
                vote<=0;budget<=vote;at_issue<=wd[4:1];
            end
            if(close)begin budget<=0;owed<=budget && ask;end
            if(display)owed<=0;
        end
        // Test observer remembers the last visible number across reset.
        if(display)last_display<=nv[4:1];
    end
    wire wrong_write=wr && (!vote || wd!=nv+2 || wd[0] || wd[15:5]!=11'h0a1);
    wire bad_credit=credit && (!budget || !live || nv[4:1]!=at_issue ||
                      source_label!={8'd0,2'd1,2'd1,4'd1,1'b0,at_issue});
    wire bad_display=display && (!owed || stop || nv[4:1]!=at_issue ||
                                 last_display>=nv[4:1] || live);
    assign bad=nv[0] || nv[15:5]!=11'h0a1 || wrong_write || bad_credit ||
               bad_display || (ask && (!close || valid)) ||
               (wr && (live || display)) || (locked && (display || live));
endmodule
