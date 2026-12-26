// A frame can use amber once, only during a live, independently opened turn.
// One exclusive, persistent seat word. Every durable value is CLOSED.
// Commands are protected panel edges. Both lines must return low to rearm.
// 00 neutral, 01 start without a grant, 10 start with permission, 11 invalid.
module turn_guard(
    input wire clk,reset_n,
    input wire [1:0] command,
    input wire end_now,readable,done,
    input wire [7:0] fence,
    input wire [15:0] journal,
    output wire write_nv, output wire [15:0] write_data,
    output wire ready,live,credit,locked,ask,show_card,
    output wire [20:0] source_label,
    output reg [3:0] phase,
    // The trusted source attaches the label before buffering a frame.
    // The writer can choose piece/valid/halted/trap, never the label.
    input wire [20:0] rx_label,
    input wire valid,halted,trap,
    input wire [8:0] piece
);
    localparam RELEASE=0,READY=1,SEAL=2,CHECK=3,PRIME=4,LIVE=5,FINISH=6,FAULT=7;
    wire [15:0] offered,retired;
    wire valid_word,valid_offer;
    // Compose the two existing PECAN seat operations combinationally.
    // Only the result of retirement is connected to the NV write bus.
    seat_rule issue(journal,2'd1,1'b0,3'd1,2'd0,1'b1,1'b0,13'd0,
                    valid_word,offered,);
    seat_rule retire(offered,2'd1,1'b0,3'd2,2'd0,1'b1,1'b0,13'd0,
                     valid_offer,retired,);
    wire suitable=valid_word && journal[15:10]==6'd5 && !journal[0] &&
                  !fence[0] && readable;
    wire room=journal[4:0]<30 && valid_offer && offered[0] && !retired[0];
    reg [7:0] owner;
    reg [15:0] previous,seal,shadow;
    reg funded;
    wire lost=!readable || fence!=owner || fence[0];
    wire changed=lost || journal!=seal;
    wire stop=end_now || trap;
    assign write_data=seal;
    assign write_nv=reset_n && phase==SEAL && !stop && !lost && journal==previous;
    assign locked=reset_n && phase==FAULT;
    assign ready=reset_n && phase==READY && suitable && !stop;
    assign live=reset_n && phase==LIVE && !changed && !stop;
    assign credit=live && funded && shadow[0];

    // Shadow is volatile and usable only by this instance of the question port.
    // A closed turn uses number zero, which never names an issued grant.
    wire [3:0] number=funded?seal[4:1]:4'd0;
    wire [20:0] context_id={owner,2'd1,2'd1,4'd1,1'b0,number};
    assign source_label=live?context_id:21'd0;
    wire matching=live && rx_label==context_id;
    wire ending=matching && halted;
    wire port_reset_n=reset_n && (phase==PRIME || phase==LIVE || phase==FINISH);
    wire [63:0] image={32'd0,shadow,16'd0};
    wire [1:0] dest,seat,light;
    wire [15:0] payload;
    wire [12:0] ticket;
    wire idle,hold,writing,running,proposal,card;
    wire [7:0] frame_owner;
    wire invalid_write=writing && (dest!={1'b0,owner[1]} || seat!=1 || payload!=seal);
    wire port_error=hold || invalid_write ||
        (phase==LIVE && (!running || frame_owner!=owner || (funded && ticket!=context_id[12:0])));
    ask_port port(.clk(clk),.reset_n(port_reset_n),.turn(phase==PRIME),
        .stop_now(stop || changed),.panel(2'b00),.valid(matching && valid),
        .halted(ending),.trap(trap),.piece(piece),.fence(fence),
        .a(owner[1]?64'd0:image),.b(owner[1]?image:64'd0),
        .done(writing),.readable(readable),.wr(writing),.idle(idle),.hold(hold),
        .destination(dest),.word_index(seat),.wdata(payload),.active(running),
        .proposal(proposal),.show_card(card),.observed_light(light),
        .seat_word(),.turn_fence(frame_owner),.ticket(ticket));
    assign ask=ending && proposal && !port_error;
    assign show_card=reset_n && phase==FINISH && !stop && !changed && !port_error &&
                     shadow==seal && card;

    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            phase<=RELEASE;owner<=0;previous<=0;seal<=0;shadow<=0;funded<=0;
        end else if(phase>=SEAL && phase<=FINISH && stop)begin
            phase<=RELEASE;shadow<=0;funded<=0;
        end else case(phase)
            RELEASE:begin
                shadow<=0;funded<=0;
                if(command==0 && !stop && !valid && !halted)phase<=READY;
            end
            READY:if(command!=0)begin
                if(!ready || valid || halted || command==3)phase<=RELEASE;
                else if(command==2 && !room)phase<=RELEASE;
                else begin
                    owner<=fence;previous<=journal;funded<=command==2;
                    seal<=command==2?retired:journal;
                    phase<=command==2?SEAL:CHECK;
                end
            end
            SEAL:if(lost || journal!=previous)phase<=FAULT;
                 else if(done)phase<=CHECK;
            CHECK:if(changed)phase<=FAULT;
                  else begin
                      shadow<=funded?seal-16'd1:seal;
                      phase<=PRIME;
                  end
            PRIME:if(changed || port_error)begin phase<=FAULT;shadow<=0;end
                  else phase<=LIVE;
            LIVE:if(changed || port_error)begin phase<=FAULT;shadow<=0;funded<=0;end
                 else if(ending)begin
                     // Valid ASK goes only to the already armed PECAN dock.
                     // The live ticket cannot admit a second message.
                     if(ask && funded)phase<=FINISH;
                     else begin phase<=RELEASE;shadow<=0;funded<=0;end
                 end
            FINISH:if(changed || port_error)begin phase<=FAULT;shadow<=0;funded<=0;end
                   else if(writing)shadow<=payload;
                   else if(idle)begin phase<=RELEASE;shadow<=0;funded<=0;end
            default:begin phase<=FAULT;shadow<=0;funded<=0;end
        endcase
    end
endmodule
