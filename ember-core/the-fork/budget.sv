// Public scheduling depends exclusively on reset and the launch edge.
// There is no early-completion or branch input.
module fork_timer #(parameter integer EDGES=25079)(
    input wire clk,reset_n,start,
    output wire finished
);
    reg [14:0] left;
    reg active;
    assign finished=active && left==0;
    always @(posedge clk)begin
        if(!reset_n)begin left<=0;active<=0;end
        else if(start && !active)begin left<=15'(EDGES);active<=1;end
        else if(left!=0)left<=left-1'b1;
    end
endmodule

// This walker, including section, phase, drained and packet outputs,
// is now private. Only the clock schedule above crosses the boundary.
module walk #(parameter integer BITS=32, LANES=1)(
    input wire clk,reset_n,start,upper,
    output reg emit,output wake_block_t item,output wire finished,drained,
    output reg [4:0] phase,output reg [3:0] section
);
    localparam IDLE=0,LEAD=1,TRAYS=2,BOXES=3,PAD=4;
    localparam integer EDGES=(BITS==32)?25079:24341;
    wire head_active=phase==LEAD;
    wire tray_active=phase==TRAYS;
    wire crate_active=phase==BOXES;
    wire lead_emit,tray_emit,tail_emit,lead_done,tray_done,tail_done;
    wire [3:0] lead_section,tray_section;
    wake_block_t lead_item,tray_item,tail_item;
    fork_timer #(.EDGES(EDGES)) timer(.clk(clk),.reset_n(reset_n),.start(start),.finished(finished));
    front #(.BITS(BITS),.LANES(LANES)) head(
        .clk(clk),.reset_n(reset_n),.run(head_active),.emit(lead_emit),
        .item(lead_item),.final_tick(lead_done),.section(lead_section));
    windows #(.BITS(BITS)) trays(
        .clk(clk),.reset_n(reset_n),.run(tray_active),
        .emit(tray_emit),.item(tray_item),.finished(tray_done),.section(tray_section));
    skip #(.BITS(BITS)) tail(
        .clk(clk),.reset_n(reset_n),.run(crate_active),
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
        if(!reset_n)phase<=IDLE;
        else if(finished)phase<=PAD;
        else case(phase)
          IDLE:if(start)phase<=upper?TRAYS:LEAD;
          LEAD:if(lead_done)phase<=PAD;
          TRAYS:if(tray_done)phase<=BOXES;
          BOXES:if(tail_done)phase<=PAD;
          default:phase<=PAD;
        endcase
    end
endmodule
