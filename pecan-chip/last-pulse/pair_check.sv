// Compare both actual implementations after reset, with arbitrary future
// sender, ticket, veto, chip, memory and proof inputs. No fixed G1 here.
module pair_check(input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,input wire [12:0] tag,
    input wire [15:0] word_q,input wire durable,output wire mismatch);
    wire ready,wr,blink,r2,w2,b2;
    wire [2:0] event_out,e2;
    wire [15:0] wdata,d2;
    pin_gate g(.*);
    before_gate old(.ready(r2),.wr(w2),.blink(b2),.event_out(e2),.wdata(d2),.*);
    assign mismatch={ready,wr,blink,event_out,wdata}!={r2,w2,b2,e2,d2};
endmodule
