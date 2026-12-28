// An optional stricter contract for the same interface. Each new sampled
// cue supersedes any prepared proposal that has not yet reached PECAN.
// Command 0 rest, 1 remember feature, 2 prepare, 3 submit.
// Modes 0..5 reproduce the existing warm-reload study. 6 clears payloads,
// 7 invalidates them independently, 8 encodes four states, 9 omits rearming.
module queue_port #(parameter integer MODE=8)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,input wire feature,
    input wire approve,owner_live,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    output wire [7:0] draft,output wire ready,wr,
    output wire [15:0] wdata,output wire blink,
    output wire [2:0] event_out,
    output wire closed,load_write,bound,output wire [1:0] action,
    output wire [7:0] resident,output wire [2:0] stage
);
    generate if(MODE<6) begin: original
        echo #(.MODE(MODE)) base(.*);
    end else begin: latest
        wire request;
        wire [1:0] local_input={1'b0,request};
        interlock chip(.*);
        wire active=bound && ready;
        if(MODE<8) begin: direct
            reg primed,cue,pending,cv,qv;
            assign request=active && primed && command==3 && pending && (MODE==6 || qv);
            always @(posedge clk or negedge main_ok)begin
                if(!main_ok)begin
                    primed<=0;cue<=0;pending<=0;cv<=0;qv<=0;
                end else if(!active)begin
                    if(MODE==6)begin cue<=0;pending<=0;end
                    primed<=0;cv<=0;qv<=0;
                end else if(!primed)begin
                    if(command==0 && !approve)primed<=1;
                end else case(command)
                    1:begin
                        cue<=feature;cv<=1;
                        if(MODE==6)pending<=0;
                        qv<=0;
                    end
                    2:begin pending<=cue;qv<=cv;end
                    3:begin pending<=0;qv<=0;end
                    default:;
                endcase
            end
        end else begin: compressed
            localparam [1:0] COLD=0,EMPTY=1,REMEMBERED=2,PREPARED=3;
            reg [1:0] progress;
            assign request=active && command==3 && progress==PREPARED;
            always @(posedge clk or negedge main_ok)begin
                if(!main_ok)progress<=COLD;
                else if(!active)progress<=COLD;
                else if(progress==COLD && MODE!=9)begin
                    if(command==0 && !approve)progress<=EMPTY;
                end else case(command)
                    1: progress<=feature ? REMEMBERED:EMPTY;
                    2: if(progress==REMEMBERED)progress<=PREPARED;
                    3: if(progress==PREPARED)progress<=EMPTY;
                    default: if(MODE==9 && progress==COLD)progress<=EMPTY;
                endcase
            end
        end
    end endgenerate
endmodule
