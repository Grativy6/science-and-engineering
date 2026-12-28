// Break before make. A four-entry synthetic policy is the whole resident
// here. Only this state machine can change its contents. All helpers live
// on the draft side. The grant memory and human panel remain independent.
module interlock #(parameter [7:0] ENROLLED_IMAGE=8'h24)(
    input wire clk,main_ok,
    input wire replace,part_valid,finish,
    input wire [1:0] part,part_data,
    input wire [1:0] local_input,
    input wire approve,owner_live,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    output wire [7:0] draft,
    output wire ready,wr,output wire [15:0] wdata,output wire blink,
    output wire [2:0] event_out,
    output wire closed,load_write,bound,
    output wire [1:0] action,output wire [7:0] resident,
    output wire [2:0] stage
);
    localparam [2:0] PARK=0, ISOLATE=1, FILL=2, CHECK=3, NEUTRAL=4, OPEN=5;
    reg [2:0] state,count;
    reg [7:0] image;
    wire matches_all=image==ENROLLED_IMAGE;
    wire changing=replace || part_valid || finish;
    wire linked=main_ok && state==OPEN;
    wire [1:0] selected=image[{local_input,1'b0}+:2];
    wire idle_gate=!ready && !wr && !blink && event_out==0;
    assign closed=main_ok && state==FILL && idle_gate;
    assign load_write=closed && !replace && !finish && part_valid &&
                      count<4 && part==count[1:0];
    assign bound=linked && !changing && matches_all;
    assign action=bound ? selected : 2'b00;
    assign resident=image;
    assign stage=state;

    // The fixture reuses the same public name and session even after a
    // reload. No trusted host bit may simply tell this gate "verified".
    // An outstanding action can be quashed by change before the next step.
    home protected_side(.clk(clk),.main_ok(linked),.approve(approve),.owner_live(owner_live),
        .verified_local(bound),.changed(changing),.enrolled(enrolled),
        .approved_load(approved_load),.live_load(8'h31),.measured_resident(8'he1),
        .intent(action),.tag(tag),.word_q(word_q),.durable(durable),
        .draft_a(draft_a),.draft_b(draft_b),.helper(helper),.draft(draft),
        .ready(ready),.wr(wr),.wdata(wdata),.blink(blink),.event_out(event_out));
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin
            state<=PARK;count<=0;image<=0;
        end else begin
            if(load_write) image[{part,1'b0}+:2]<=part_data;
            if(replace)begin state<=ISOLATE;count<=0;end
            else case(state)
                PARK: state<=PARK;
                ISOLATE: if(idle_gate && !part_valid && !finish)state<=FILL;
                FILL: begin
                    if(finish) state<=!part_valid && count==4 ? CHECK:PARK;
                    else if(part_valid)begin
                        if(load_write)count<=count+1'b1;
                        else state<=PARK;
                    end
                end
                CHECK: state<=!changing && matches_all ? NEUTRAL:PARK;
                NEUTRAL: begin
                    if(changing || !matches_all)state<=PARK;
                    else if(!approve && selected==0)state<=OPEN;
                end
                OPEN: if(changing || !matches_all)state<=PARK;
                default: state<=PARK;
            endcase
        end
    end
endmodule
