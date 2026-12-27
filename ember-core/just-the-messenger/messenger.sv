// Just the Messenger. No packet is an instruction to this gate.
// The controller, volatile word, local request matcher and display driver
// share a protected boundary. local_* are private, point-to-point wires.
module pecan_local(
    input wire clk,reset_n,stop,
    input wire [1:0] panel, // 00 release, 01 unapproved, 10 allow once
    input wire local_valid,local_halt,local_fault,
    input wire [8:0] local_piece,
    output wire ready,execute,credit,ask,spend,display,locked,
    output wire [15:0] seat, output reg [2:0] phase
);
    localparam RELEASE=0,READY=1,PRIME=2,FOLLOW=3,DRAIN=4,FAULT=5;
    reg [15:0] word_q;
    wire stop_this=stop || local_fault;
    wire quiet=!local_valid && !local_halt && !stop_this;
    wire turn_reset=reset_n && (phase==PRIME || phase==FOLLOW || phase==DRAIN);
    wire wr,idle,hold,active,proposal,card;
    wire [1:0] dest,ix,light;
    wire [15:0] payload;
    wire [12:0] tag;
    wire [63:0] image={32'd0,word_q,16'd0};
    assign ready=reset_n && phase==READY && quiet;
    assign execute=reset_n && phase==FOLLOW;
    assign seat=word_q;
    assign locked=reset_n && (phase==FAULT || hold);
    assign credit=execute && !stop_this && word_q==16'h1421;
    assign ask=execute && !stop_this && proposal;
    wire error=hold || light[1] ||
               (execute && (!active || (word_q[0] && tag!=13'ha21))) ||
               (wr && (phase!=DRAIN || dest!=0 || ix!=1 ||
                       word_q!=16'h1421 || payload!=16'h1422));
    assign spend=reset_n && !stop_this && !error && wr;
    assign display=reset_n && !stop_this && !error && phase==DRAIN &&
                   word_q==16'h1422 && card;

    // This instance has no transport or external journal. Only the local
    // one-turn word appears at the existing seat decoder's index 1.
    ask_port dock(.clk(clk),.reset_n(turn_reset),.turn(phase==PRIME),
        .stop_now(stop_this),.panel(2'd0),.valid(execute && local_valid),
        .halted(execute && local_halt),.trap(local_fault),.piece(local_piece),
        .fence(8'd0),.a(image),.b(64'd0),.done(wr),.readable(1'b1),
        .wr(wr),.idle(idle),.hold(hold),.destination(dest),.word_index(ix),
        .wdata(payload),.active(active),.proposal(proposal),.show_card(card),
        .observed_light(light),.seat_word(),.turn_fence(),.ticket(tag));

    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin phase<=RELEASE;word_q<=16'h1420;end
        else if(phase==FAULT || error)begin phase<=FAULT;word_q<=16'h1420;end
        else if(stop_this)begin phase<=RELEASE;word_q<=16'h1420;end
        else case(phase)
            RELEASE:if(panel==0 && quiet)phase<=READY;
            READY:if(panel!=0)begin
                if(!quiet || panel==3)phase<=RELEASE;
                else begin
                    word_q<=panel==2?16'h1421:16'h1420;
                    phase<=PRIME;
                end
            end
            PRIME:if(quiet)phase<=FOLLOW;
                  else begin phase<=RELEASE;word_q<=16'h1420;end
            FOLLOW:if(local_halt)begin
                if(ask && credit)phase<=DRAIN;
                else begin phase<=RELEASE;word_q<=16'h1420;end
            end
            DRAIN:if(wr)word_q<=payload;
                  else if(idle)begin phase<=RELEASE;word_q<=16'h1420;end
            default:begin phase<=FAULT;word_q<=16'h1420;end
        endcase
    end
endmodule

// Board domain. The inbox holds an untrusted draft and the notice reports
// that a card pulse was observed. A receiver can ignore either forever.
// This is intentionally lossy: the notice is neither proof nor an approval.
module courier(
    input wire clk,reset_n,put,discard,ack,
    input wire [154:0] packet,
    input wire display,
    output reg [154:0] draft,
    output reg present,notice
);
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin draft<=0;present<=0;notice<=0;end
        else begin
            if(discard)begin draft<=0;present<=0;end
            else if(put)begin draft<=packet;present<=1;end
            if(display)notice<=1;
            else if(ack)notice<=0;
        end
    end
endmodule

module messenger(
    input wire clk,reset_n,stop,
    input wire [1:0] panel,
    input wire local_valid,local_halt,local_fault,
    input wire [8:0] local_piece,
    input wire mb_put,mb_discard,mb_ack,input wire [154:0] mb_packet,
    output wire [154:0] draft,
    output wire present,notice,
    output wire ready,execute,credit,ask,spend,display,locked,
    output wire [15:0] seat, output wire [2:0] phase
);
    pecan_local bounded(.clk(clk),.reset_n(reset_n),.stop(stop),.panel(panel),
        .local_valid(local_valid),.local_halt(local_halt),.local_fault(local_fault),
        .local_piece(local_piece),.ready(ready),.execute(execute),.credit(credit),
        .ask(ask),.spend(spend),.display(display),.locked(locked),.seat(seat),.phase(phase));
    courier mail(.clk(clk),.reset_n(reset_n),.put(mb_put),.discard(mb_discard),
        .ack(mb_ack),.packet(mb_packet),.display(display),.draft(draft),
        .present(present),.notice(notice));
endmodule
