// One protected grant for one local amber lamp. The panel and measured-load
// verifier are independent trusted inputs. The host cannot drive them.
// The 8-bit fuse stands for a provisioned local hardware identity, not a key.
module pin_gate #(parameter [7:0] FUSE=8'hd9)(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,
    input wire [12:0] tag,
    input wire [15:0] word_q,input wire durable,
    output wire ready,wr,output wire [15:0] wdata,output reg blink,
    output wire [2:0] event_out
);
    localparam [2:0] BOOT=0, WAITING=1, SEAL=2, DECIDE=3, SPENT=4;
    reg [2:0] phase;
    reg [15:0] expected;
    // The accepted amber digit is odd. After the +1 commit it is twice
    // the grant number. The committed word carries module and epoch too.
    wire [12:0] admitted={2'd2,expected[11:10],expected[15:12],1'b0,expected[4:1]};
    wire [15:0] predecessor={expected[15:5],expected[4:1]-4'd1,1'b1};
    reg [7:0] session;
    reg live_ticket,owner_ticket,committed;
    wire valid,spend;
    wire [15:0] next_word;
    wire local_ok=main_ok && owner_live && verified_local && !changed &&
                  (enrolled==FUSE) && (approved_load==live_load);
    wire owner_ok=main_ok && owner_live;
    // Save My Seat's exact comparison: seat 2, installed module, epoch,
    // amber route, live grant number. Only asking is connected here.
    seat_rule rule(.word_q(word_q),.seat(2'd2),.lamp(1'b0),.operation(3'd0),
        .install(2'd0),.qualified(local_ok),.paused(1'b0),.verified_tag(tag),
        .valid(valid),.next_word(next_word),.spending(spend));
    assign ready=main_ok && phase==WAITING;
    wire accept=ready && approve && valid && spend && local_ok;
    wire same=tag==admitted && live_load==session;
    // A short stop or an unplug/replug can clear, never create, a ticket.
    always @(posedge clk or negedge local_ok)
        if(!local_ok) live_ticket<=0;
        else if(accept) live_ticket<=1;
        else if(phase==DECIDE || (phase==SEAL && !same)) live_ticket<=0;
    always @(posedge clk or negedge owner_ok)
        if(!owner_ok) owner_ticket<=0;
        else if(accept) owner_ticket<=1;
        else if(phase==DECIDE) owner_ticket<=0;
    // One writer with no other operation between the compare and the commit.
    // The low grant digit was odd and advances exactly once. Atomic fixture.
    assign wr=main_ok && phase==SEAL && word_q==predecessor;
    assign wdata=wr ? expected : 16'd0;
    wire decide=main_ok && phase==DECIDE;
    wire allow=decide && committed && word_q==expected &&
        local_ok && same && live_ticket && owner_ticket;
    wire stopped=!owner_live || !owner_ticket;
    // Read only at the decision edge. No output of the recorder enters here.
    assign event_out=!decide ? 3'b000 : stopped ? 3'b001 : allow ? 3'b010 : 3'b100;
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin
            phase<=BOOT;blink<=0;committed<=0;session<=0;expected<=0;
        end else begin
            blink<=allow;
            case(phase)
              BOOT: if(!approve)phase<=WAITING;
              WAITING: if(approve)begin
                if(accept)begin
                    session<=live_load;expected<=next_word;phase<=SEAL;
                end else phase<=SPENT;
              end
              SEAL:begin committed<=wr && durable;phase<=DECIDE;end
              default:phase<=SPENT;
            endcase
        end
    end
endmodule
