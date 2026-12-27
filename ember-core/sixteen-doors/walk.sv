// Sixteen private address ranges share one walker. One phase counter
// runs on a search edge. Later, only a spare replay can borrow the
// same diagonal accumulator, with the walker parked in PAD.
module walk #(parameter integer BITS=32, LANES=1)(
    input wire clk,reset_n,start,
    input wire [3:0] route,
    input wire seek,input wake_block_t window,
    output wire seek_last,output wire [32:0] seek_value,
    output reg emit,output wake_block_t item,output wire finished,drained,
    output reg [4:0] phase,output reg [3:0] section
);
    localparam IDLE=0,LEAD=1,TRAYS=2,BOXES=3,PAD=4;
    localparam integer EDGES=(BITS==32)?3297:3111;
    reg [3:0] chosen;
    wire [3:0] active=phase==IDLE ? route : chosen;
    wire head_active=phase==LEAD;
    wire tray_active=phase==TRAYS;
    wire crate_active=phase==BOXES;
    wire lead_emit,tray_emit,tail_emit,lead_done,tray_done,tail_done;
    wire [3:0] lead_section,tray_section;
    wake_block_t lead_item,tray_item,tail_item;
    fork_timer #(.EDGES(EDGES)) timer(.clk(clk),.reset_n(reset_n),.start(start),.finished(finished));
    front #(.BITS(BITS),.LANES(LANES)) head(
        .clk(clk),.reset_n(reset_n),.run(head_active),.part(active),
        .seek(seek && phase==PAD),.window(window),.seek_last(seek_last),.seek_value(seek_value),
        .emit(lead_emit),.item(lead_item),.final_tick(lead_done),.section(lead_section));
    windows #(.BITS(BITS)) trays(
        .clk(clk),.reset_n(reset_n),.run(tray_active),.part(active),
        .emit(tray_emit),.item(tray_item),.finished(tray_done),.section(tray_section));
    skip #(.BITS(BITS)) tail(
        .clk(clk),.reset_n(reset_n),.run(crate_active),.part(active),
        .emit(tail_emit),.item(tail_item),.finished(tail_done),
        .testing(),.checking(),.quick(),.width(),.caps(),.phase_number());
    assign drained=phase==PAD || (crate_active && tail_done);
    always @* begin
        case(phase)
          LEAD:begin emit=lead_emit;item=lead_item;section=lead_section;end
          TRAYS:begin emit=tray_emit;item=tray_item;section=tray_section;end
          BOXES:begin emit=tail_emit;item=tail_item;section=8;end
          default:begin emit=0;item='0;section=0;end
        endcase
        if(finished || drained)emit=0;
    end
    always @(posedge clk)begin
        if(!reset_n)begin phase<=IDLE;chosen<=0;end
        else if(finished)phase<=PAD;
        else case(phase)
          IDLE:if(start)begin
              chosen<=route;
              phase<=route<(BITS==32?8:7)?LEAD:route<(BITS==32?11:10)?TRAYS:BOXES;
          end
          LEAD:if(lead_done)phase<=PAD;
          TRAYS:if(tray_done)phase<=(BITS==33 && chosen==9)?BOXES:PAD;
          BOXES:if(tail_done)phase<=PAD;
          default:phase<=PAD;
        endcase
    end
endmodule
