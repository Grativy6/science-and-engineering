// A single, closed vocabulary output. Match every ID including STOP.
// A prefix, a suffix, a corrupt frame or an incomplete halt cannot request.
module question_frame(
    input wire clk,reset_n,begin_frame,valid,halted,trap,
    input wire [8:0] piece,
    output wire active,proposal
);
    reg [3:0] pos;
    reg live;
    function automatic [8:0] expected(input [3:0] ix);
        // Public test protocol. Twelve successive symbols, then STOP.
        expected=ix<12 ? {5'd0,ix}+9'd1 : ix==12 ? 9'd0 : 9'd511;
    endfunction
    assign active=live;
    assign proposal=reset_n && live && pos==13 && halted && !trap && !valid;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin live<=0;pos<=0;end
        else if(begin_frame)begin live<=1;pos<=0;end
        else if(trap || halted)live<=0;
        else if(live && valid)
            pos<=pos<13 && piece==expected(pos)?pos+1'b1:4'd15;
    end
endmodule

// One direct, physically assumed port. Seat index 1, module 1, binding 1.
// Amber is dedicated to a single fixed question. Blue is unrelated.
// The model provides ONLY valid, piece, halted and trap. All other inputs
// belong to the trusted panel, sequencer, dock or persistent memory.
module ask_port(
    input wire clk,reset_n,turn,stop_now,
    input wire [1:0] panel, // 0 idle, 1 issue/renew amber, 2 retire amber
    input wire valid,halted,trap,
    input wire [8:0] piece,
    input wire [7:0] fence,
    input wire [63:0] a,b,
    input wire done,readable,
    output wire wr,idle,hold,
    output wire [1:0] destination,word_index,
    output wire [15:0] wdata,
    output wire active,proposal,show_card,
    output wire [1:0] observed_light,
    output wire [15:0] seat_word,
    output wire [7:0] turn_fence,
    output wire [12:0] ticket
);
    localparam [1:0] SEAT=1,MODULE_ID=1;
    localparam [3:0] BINDING=1;
    assign seat_word=fence[1]?b[31:16]:a[31:16];
    wire [4:0] amber=seat_word[4:0];
    // Carry the current or latest retired number. No grant is number 0.
    // A replacement grant that opens during inference has a higher number.
    wire [3:0] grant_no=amber[4:1]+{3'b000,amber[0]};
    reg [7:0] owner;
    reg [3:0] number;
    reg qualified,aborted;
    wire start=turn && idle && !active && panel==0 && !stop_now && !trap &&
               !valid && !halted;
    question_frame parser(clk,reset_n,start,valid,halted,trap,piece,active,proposal);
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin owner<=0;number<=0;qualified<=0;aborted<=1;end
        else if(start)begin
            owner<=fence;
            number<=grant_no;
            qualified<=readable && !fence[0] &&
                       seat_word[15:10]=={BINDING,MODULE_ID} &&
                       amber!=31 && seat_word[9:5]!=31;
            aborted<=0;
        end else if(stop_now || trap || !readable || fence!=owner)aborted<=1;
    end
    assign turn_fence=owner;
    assign ticket={SEAT,MODULE_ID,BINDING,1'b0,number};
    wire admin=(panel==1 || panel==2) && !stop_now && idle;
    wire veto=stop_now || aborted || trap || !readable || fence!=owner;
    wire send=proposal && qualified && !veto && panel==0;
    wire [1:0] live;
    // The trusted panel wins simultaneous admission. A stop clamps light
    // immediately. A sampled stop also cancels this turn through commit.
    // An admin operation carries no lamp permit and can retire a vetoed turn.
    dock_owner dock(.clk(clk),.reset_n(reset_n),.inhibit(stop_now || (!admin && veto)),
        .fence(fence),.a(a),.b(b),.cmd(admin?3'd6:3'd0),
        .port_id(admin?fence[1]:owner[1]),.generation(admin?fence[7:1]:owner[7:1]),
        .panel_ok(admin),.mail_ok(send),.verified(1'b0),.readable(readable),
        .quiescent(1'b0),.seat(SEAT),.slot(2'd0),.lamp(1'b0),
        .seat_op({1'b0,panel}),.tag(ticket),.done(done),.idle(idle),.wr(wr),
        .hold(hold),.live(live),.destination(destination),.word_index(word_index),
        .wdata(wdata),.light(observed_light));
    // Only this pulse reaches the card display. Its one immutable string
    // is "Would you like a hint?". Trace pins are test instruments.
    assign show_card=reset_n && !veto && observed_light==2'b01;
endmodule
