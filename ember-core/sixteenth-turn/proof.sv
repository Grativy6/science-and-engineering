// Local algebra over all 16 generation bits and all 16 seat bits.
// Reversing order twice is the identity. New grant increments the
// logical ordinal. On a rotation, only the high word can change.
module algebra(input wire [15:0] gen,word_q, output wire bad);
    wire [15:0] decoded,encode_again,rotated,raw_next;
    wire [15:0] next_high=gen+16'd1;
    slot_map a(gen[0],word_q,decoded);
    slot_map b(gen[0],decoded,encode_again);
    slot_map c(next_high[0],word_q,rotated);
    slot_map d(gen[0],decoded+16'd2,raw_next);
    wire [19:0] n=20'd15*gen+decoded[4:1];
    wire [19:0] rolled=20'd15*next_high+rotated[4:1];
    wire [4:0] after=gen[0]?5'd15-{1'b0,raw_next[4:1]}:{1'b0,raw_next[4:1]};
    wire [19:0] next_n=gen*20'd15+after;
    wire full=decoded[4:1]==15;
    assign bad=(word_q!=encode_again) || (!word_q[0] && (
        (full && gen!=65535 && (rolled!=n || rotated[4:0]!=0)) ||
        (!full && (raw_next[0] || raw_next[15:5]!=word_q[15:5] || next_n!=n+1)) ||
        (n>983040 || ((n==983040)!=(full && gen==65535)))));
endmodule

// Start on the first full row. Across this 32-sample window a second
// 15-grant row cannot complete. The only possible usable generation is 1.
// Independent observer counts delivery events with the exact protected
// tag. An old completion, partial new frame or duplicate cannot pay.
module seam_bound(input wire clk,reset_n,readable,end_now,done,valid,halted,trap,
    input wire [1:0] command,input wire [36:0] rx_label,input wire [8:0] piece,
    output wire bad,show_card);
    reg [15:0] q=16'h143e,gen=0;
    wire write_seat,write_gen,ready,live,credit,locked,exhausted,ask;
    wire [15:0] sdata,gdata,logical_word;
    wire [36:0] source_label;
    wire [2:0] phase;
    wire [3:0] inner_phase;
    rolling_turn dut(.clk(clk),.reset_n(reset_n),.command(command),.end_now(end_now),
      .readable(readable),.done(done),.fence(8'b0),.seat_nv(q),.gen_nv(gen),
      .write_seat(write_seat),.write_gen(write_gen),.seat_data(sdata),.gen_data(gdata),
      .ready(ready),.live(live),.credit(credit),.locked(locked),.exhausted(exhausted),
      .ask(ask),.show_card(show_card),.source_label(source_label),
      .rx_label(rx_label),.valid(valid),.halted(halted),.trap(trap),.piece(piece),
      .logical_word(logical_word),.phase(phase),.inner_phase(inner_phase));
    always @(posedge clk)begin
        if(done && write_seat)q<=sdata;
        if(done && write_gen)gen<=gdata;
    end

    reg [5:0] accepted=0;
    reg [3:0] last=0;
    reg paid=0,voted=0,pulse_due=0;
    wire [3:0] grant_no=4'd15-q[4:1];
    wire [36:0] reference={16'd1,8'd0,2'd1,2'd1,4'd1,1'b0,grant_no};
    wire tagged_here=live && rx_label==reference;
    wire close=live && halted && rx_label==source_label;
    always @(posedge clk)begin
        if(show_card)last<=grant_no;
        if(!live || close)accepted<=0;
        else if(tagged_here && valid)accepted<=accepted+1'b1;
        if(!reset_n || trap || end_now || !readable)begin
            voted<=0;paid<=0;pulse_due<=0;
        end else begin
            if(ready && command!=0)begin voted<=command==2;paid<=0;pulse_due<=0;end
            if(write_seat && done)begin paid<=voted;voted<=0;end
            if(close)begin
                paid<=0;
                pulse_due<=paid && tagged_here && accepted==13 && !valid;
            end
            if(show_card)pulse_due<=0;
        end
    end
    assign bad=(write_seat && write_gen) || q[0] || q[15:5]!=11'h0a1 ||
        (write_gen && (gen!=0 || gdata!=1 || q!=16'h143e || !voted || live)) ||
        (write_seat && (gen!=1 || sdata!=q-2 || !voted || live)) ||
        (credit && (gen!=1 || grant_no==0 || source_label!=reference || !paid)) ||
        (ask && credit && (!tagged_here || accepted!=13 || !halted || valid)) ||
        (show_card && (!pulse_due || last>=grant_no || gen!=1 || !reset_n || live));
endmodule
