// Unconstrained load, reset, memory, panel, local lesson and draft controls.
// Independent ordered-load monitor and G1 data-causality check.
module monitor(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,local_input,
    input wire approve,owner_live,
    input wire [7:0] enrolled,approved_load,draft_a,draft_b,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,helper,
    output wire bad,blink,bound,load_write,output wire [7:0] resident
);
    wire [7:0] draft;wire ready,wr,closed;wire [15:0] wdata;
    wire [1:0] action;wire [2:0] event_out,stage;
    interlock gate(.*);
    reg [3:0] parts;
    reg [7:0] copied;
    reg earlier_quiet,admitted,retired,eligible;
    wire stable=bound && owner_live && enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    always @(posedge clk)begin
        if(!main_ok || replace)begin
            parts<=0;copied<=0;earlier_quiet<=0;admitted<=0;retired<=0;eligible<=0;
        end else begin
            if(load_write)begin
                parts[part]<=1;
                copied[{part,1'b0}+:2]<=part_data;
            end
            earlier_quiet<=!blink && !ready && !wr && !bound && event_out==0;
            admitted<=stable && ready && approve && local_input==1 && word_q==16'h1401;
            retired<=stable && admitted && wr && durable && word_q==16'h1401 && wdata==16'h1402;
            eligible<=stable && retired && word_q==16'h1402;
        end
    end
    wire [3:0] expected=part==0?0:part==1?1:part==2?3:7;
    wire version_bad=bound && (parts!=15 || copied!=8'h24 || resident!=copied);
    wire write_bad=load_write && (!earlier_quiet || parts!=expected || wr || blink || ready || bound);
    // For this property, constrain the seat word at admission to G1 via
    // the environment word choices in check.py.
    assign bad=version_bad || write_bad || (blink && !eligible);
endmodule
