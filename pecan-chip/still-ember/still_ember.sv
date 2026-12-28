// One local action. The two external data paths are structurally separate.
// STYLE 0 is the direct Last Pulse extension. STYLE 1 folds the commit
// result into the decision states. STYLE 2 also remembers the original
// odd digit instead of reconstructing it. All keep full final readback.
module still_ember #(parameter integer STYLE=1)(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,measured_resident,
    input wire [1:0] intent,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    output wire ready,wr,output wire [15:0] wdata,output reg blink,
    output wire [2:0] event_out
);
    localparam [2:0] BOOT=0, WAITING=1, SEAL=2, DECIDE=3, SPENT=4, MISS=5;
    wire neutral,attempt,asks,local_ok;
    ember_port port(.*);
    reg [2:0] phase;
    reg [15:0] stored;
    wire [15:0] expected=STYLE==2 ?
        {stored[15:5],stored[4:1]+4'd1,1'b0} : stored;
    reg [7:0] session;
    reg live_ticket,owner_ticket,committed;
    wire valid,spend;
    wire [15:0] next_word;
    wire [12:0] admitted={2'd2,expected[11:10],expected[15:12],1'b0,expected[4:1]};
    wire [15:0] predecessor=STYLE==2 ? {stored[15:1],1'b1} :
        {expected[15:5],expected[4:1]-4'd1,1'b1};
    wire same=tag==admitted && live_load==session;
    wire owner_ok=main_ok && owner_live;
    seat_rule rule(word_q,2'd2,1'b0,3'd0,2'd0,local_ok,1'b0,tag,valid,next_word,spend);
    assign ready=main_ok && phase==WAITING;
    wire accept=ready && asks && valid && spend && local_ok;
    wire decision=phase==DECIDE || (STYLE!=0 && phase==MISS);
    always @(posedge clk or negedge local_ok)
        if(!local_ok) live_ticket<=0;
        else if(accept) live_ticket<=1;
        else if(decision || (phase==SEAL && !same)) live_ticket<=0;
    always @(posedge clk or negedge owner_ok)
        if(!owner_ok) owner_ticket<=0;
        else if(accept) owner_ticket<=1;
        else if(decision) owner_ticket<=0;
    assign wr=main_ok && phase==SEAL && word_q==predecessor;
    assign wdata=wr ? expected : 16'd0;
    wire allow=main_ok && phase==DECIDE && (STYLE!=0 || committed) &&
        word_q==expected && local_ok && same && live_ticket && owner_ticket;
    assign event_out=(!main_ok || !decision) ? 3'b000 :
        (!owner_live || !owner_ticket) ? 3'b001 : allow ? 3'b010 : 3'b100;
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin
            phase<=BOOT;blink<=0;committed<=0;session<=0;stored<=0;
        end else begin
            blink<=allow;
            case(phase)
              BOOT: if(neutral)phase<=WAITING;
              WAITING: if(attempt)begin
                if(accept)begin
                    session<=live_load;stored<=STYLE==2 ? word_q : next_word;phase<=SEAL;
                end else phase<=SPENT;
              end
              SEAL:begin
                  committed<=wr && durable;
                  phase<=(STYLE==0 || (wr && durable)) ? DECIDE : MISS;
              end
              default:phase<=SPENT;
            endcase
        end
    end
endmodule

// A swappable, ordinary draft source with genuine, observable data output.
// No model slot, draft bit or acknowledgment is connected to the gate.
module home(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,measured_resident,
    input wire [1:0] intent,input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    input wire [7:0] draft_a,draft_b,input wire helper,
    output wire [7:0] draft,
    output wire ready,wr,output wire [15:0] wdata,output wire blink,
    output wire [2:0] event_out
);
    assign draft=helper ? draft_b : draft_a;
    still_ember #(.STYLE(2)) gate(.*);
endmodule
