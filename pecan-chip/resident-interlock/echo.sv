// Mutable state in front of the unchanged resident interlock.
// mode: 0 hold, 1 clear cue, 2 clear queue, 3 clear both,
//       4 retain payloads with separate validity, 5 unsafe shared validity.
// command: 0 rest, 1 remember local feature, 2 prepare pending, 3 submit.
// The two stages are distinct. A new feature need not replace prepared work.
module echo #(parameter integer MODE=3)(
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
    reg cue,pending,primed,cv,qv;
    wire enabled=bound && ready && primed;
    wire eligible=MODE==4 ? qv : MODE==5 ? cv : 1'b1;
    wire propose=enabled && command==3 && pending && eligible;
    wire [1:0] local_input={1'b0,propose};
    interlock chip(.*);
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin
            cue<=0; pending<=0; primed<=0; cv<=0; qv<=0;
        end else if(!bound || !ready)begin
            if(MODE==1 || MODE==3)cue<=0;
            if(MODE==2 || MODE==3)pending<=0;
            cv<=0; qv<=0; primed<=0;
        end else if(!primed)begin
            if(command==0 && !approve)primed<=1;
        end else case(command)
            1:begin cue<=feature;cv<=1;end
            2:begin pending<=cue;qv<=cv;end
            3:begin pending<=0;qv<=0;end
            default:;
        endcase
    end
endmodule
