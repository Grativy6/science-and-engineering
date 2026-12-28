// A route still enters at its original first state. One synchronous ROM
// read on the launch edge. The two fences are visited in order. A skipped
// interval emits one impossible packet with its exact public extent.
module walk #(parameter integer BITS=32, LANES=1)(
    input wire clk,reset_n,start,
    input wire [3:0] route,
    input wire [32:0] offset,extent,
    input wire seek,input wake_block_t window,
    output wire seek_last,output wire [32:0] seek_value,
    output reg emit,output wake_block_t item,output wire finished,drained,
    output reg [4:0] phase,output reg [3:0] section
);
    localparam IDLE=0,LEAD=1,TRAYS=2,BOXES=3,PAD=4;
    localparam integer EDGES=BUDGET;
    reg [95:0] book [0:15];
    initial begin
ROM_CONTENTS
    end
    reg [95:0] line;
    always @(posedge clk)if(start)line<=book[route];
    function automatic bad_check(input [47:0] v);
        bad_check=(^v[14:0])!=v[45] || (^v[29:15])!=v[46] || (^v[44:30])!=v[47];
    endfunction
    reg [3:0] chosen;
    reg [1:0] step;
    reg [32:0] goal,total,low,spent;
    reg poisoned,seen;
    wire [3:0] active=phase==IDLE?route:chosen;
    wire head_active=phase==LEAD;
    wire tray_active=phase==TRAYS;
    wire crate_active=phase==BOXES;
    wire lead_emit,tray_emit,tail_emit,lead_done,tray_done,tail_done;
    wire [3:0] lead_section,tray_section;
    wire [13:0] head_mark,tray_mark,tail_mark;
    wire [13:0] current=head_active?head_mark:tray_active?tray_mark:crate_active?tail_mark:0;
    wire [47:0] token=step==0?line[47:0]:line[95:48];
    wire [13:0] fence=token[44:31];
    wire [32:0] high=step==2?total:{2'b0,token[30:0]};
    wire parity_error=bad_check(line[47:0])||bad_check(line[95:48]);
    wire live=phase!=IDLE && step!=3 && !finished;
    wire skip_now=goal<low || goal>=high;
    wire last=step==2;
    wire end_state=phase==PAD || (crate_active && tail_done);
    wire reached=last?end_state:(fence!=0 && current==fence);
    wire advance=live && (skip_now || reached);
    wire load=advance && !last;
    wire expand=live && !advance;
    assign drained=step==3 && seen && !poisoned && low==total && phase==PAD;
    wake_block_t lead_item,tray_item,tail_item,raw;
    reg raw_emit;
    fork_timer #(.EDGES(EDGES)) timer(.clk(clk),.reset_n(reset_n),.start(start),.finished(finished));
    front #(.BITS(BITS),.LANES(LANES)) head(
        .clk(clk),.reset_n(reset_n),.run(head_active),.part(active),.load_mark(load),.mark(fence),.at_mark(head_mark),
        .seek(seek && phase==PAD),.window(window),.seek_last(seek_last),.seek_value(seek_value),
        .emit(lead_emit),.item(lead_item),.final_tick(lead_done),.section(lead_section));
    windows #(.BITS(BITS)) trays(
        .clk(clk),.reset_n(reset_n),.run(tray_active),.part(active),.load_mark(load),.mark(fence),.at_mark(tray_mark),
        .emit(tray_emit),.item(tray_item),.finished(tray_done),.section(tray_section));
    skip #(.BITS(BITS)) tail(
        .clk(clk),.reset_n(reset_n),.run(crate_active),.part(active),.load_mark(load),.mark(fence),.at_mark(tail_mark),
        .emit(tail_emit),.item(tail_item),.finished(tail_done),
        .testing(),.checking(),.quick(),.width(),.caps(),.phase_number());
    always @* begin
        raw='0;raw_emit=0;section=0;
        case(phase)
          LEAD:begin raw_emit=lead_emit;raw=lead_item;section=lead_section;end
          TRAYS:begin raw_emit=tray_emit;raw=tray_item;section=tray_section;end
          BOXES:begin raw_emit=tail_emit;raw=tail_item;section=8;end
          default:begin end
        endcase
        emit=expand && raw_emit;
        item=raw;
        if(live && skip_now)begin
            item='0;item.kind=9;item.possible=0;
            item.rows[32:0]=high-low;emit=1;
        end
    end
    wire [12:0] reps;
    bundle_count #(.BITS(BITS)) length(.item(raw),.repeats(reps));
    wire [32:0] weight=raw.kind>=9 ? raw.rows[32:0] :
        33'(raw.slots)*33'(raw.span)*33'(reps);
    always @(posedge clk)begin
        if(!reset_n)begin
            phase<=IDLE;chosen<=0;step<=0;low<=0;spent<=0;
            total<=0;goal<=0;poisoned<=0;seen<=0;
        end else if(phase==IDLE && start)begin
            chosen<=route;goal<=offset;total<=extent;
            phase<=route<(BITS==32?8:7)?LEAD:route<(BITS==32?11:10)?TRAYS:BOXES;
        end else if(finished)phase<=PAD;
        else if(live)begin
            if(parity_error || high<=low || high>total || (!last && fence==0))
                poisoned<=1;
            if(advance)begin
                if(!skip_now)begin
                    if(seen || spent!=high-low)poisoned<=1;
                    seen<=1;
                end
                low<=high;step<=step+1'b1;spent<=0;
                if(last)phase<=PAD;
                else case(fence[13:12])
                    2,3:phase<=fence[12]?BOXES:TRAYS;
                    default:phase<=LEAD;
                endcase
            end else begin
                if(raw_emit)spent<=spent+weight;
                if(head_active && lead_done)phase<=PAD;
                if(tray_active && tray_done)phase<=(BITS==33 && chosen==9)?BOXES:PAD;
                if(crate_active && tail_done)phase<=PAD;
            end
        end
    end
endmodule
