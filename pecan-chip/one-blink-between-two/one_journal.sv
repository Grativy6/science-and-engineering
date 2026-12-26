// One Blink Between Two. Single serialized owner, one output path.
// All four *_ok inputs are independent trusted strobes. A presented digest
// is never self-authenticating. See the frozen enrollment in roster.svh.
// ATOMIC=1 uses one 16-bit old-or-new word. ATOMIC=0 uses A,B,selector.
// The memory adapter is external. A completion is a persistence barrier.
// LOCAL_SLOTS is for an already checked, exclusive internal connection
// from the verifier. These indices are never truncated stamp IDs.
module one_journal #(parameter ATOMIC=0, parameter LOCAL_SLOTS=0) (
    input wire clk, reset_n, stop,
    input wire update_ok, input wire [(LOCAL_SLOTS?4:256)-1:0] proposal,
    input wire panel_ok, input wire [(LOCAL_SLOTS?4:256)-1:0] panel_target,
    input wire left_ok, input wire [(LOCAL_SLOTS?4:256)-1:0] left_record,
    input wire right_ok, input wire [(LOCAL_SLOTS?4:256)-1:0] right_record,
    input wire [7:0] bank_a, bank_b, selector,
    input wire [15:0] word_q, input wire done,
    output wire wr, output wire [1:0] addr, output wire [15:0] wdata,
    output wire idle,stop_ack,hold,
    output wire [4:0] selected_code,
    output reg [1:0] start
);
    `include "roster.svh"

    localparam BOOT=0, IDLE=1, DATA=2, CHECK=3, SWITCH=4, VERIFY=5,
               FIRE=6, DRAIN=7, FAULT=8;
    reg [3:0] phase;
    reg [4:0] draft, prior;
    reg dest;
    reg [1:0] lane;
    wire sel=(selector==0);   // 0 selects B, all other byte values select A
    wire [15:0] persistent=ATOMIC ? word_q : {8'b0,sel ? bank_b : bank_a};
    wire valid=(persistent<27);
    wire [4:0] code=persistent[4:0];
    // For code=3h+s in 0..26, 11*code=32h+(h+11s), with 0<=h+11s<=30.
    // The remainder equals (code+h) mod 4, so only the low two bits matter.
    wire [8:0] wide={4'b0,code};
    wire [8:0] scaled=(wide<<3)+(wide<<1)+wide;
    wire [3:0] head=scaled[8:5];
    wire [1:0] status=code[1:0]+head[1:0];
    function automatic [3:0] resolve(input [(LOCAL_SLOTS?4:256)-1:0] port_id);
        resolve=LOCAL_SLOTS ? (port_id<9 ? port_id[3:0] : 4'd15) : slot(port_id);
    endfunction
    wire [3:0] child=resolve(proposal);
    wire can_update=update_ok && parent(child)==head;
    wire issued=panel_ok && resolve(panel_target)==head;
    wire hit_l=left_ok && resolve(left_record)==head;
    wire hit_r=right_ok && resolve(right_record)==head;
    wire [7:0] stage=dest ? bank_b : bank_a;
    wire [7:0] published=dest ? 8'h00 : 8'hff;

    assign idle=reset_n && phase==IDLE && valid;
    assign stop_ack=idle && stop && status!=1;
    assign hold=reset_n && phase==FAULT;
    assign selected_code=valid ? code : 5'd31;
    assign wr=reset_n && (phase==DATA || phase==SWITCH);
    assign addr=ATOMIC ? 2'd3 : phase==SWITCH ? 2'd2 : {1'b0,dest};
    assign wdata=(!ATOMIC && phase==SWITCH) ? {8'b0,published} : {11'b0,draft};

    // One registered event. Only a live completion, ever. STOP is a maintained
    // external clamp, held through power loss and until stop_ack.
    wire out_enable=reset_n && !stop;
    always @(posedge clk or negedge out_enable) begin
        if(!out_enable) start<=0;
        else if(phase==FIRE && persistent=={11'b0,draft}) start<=lane;
        else start<=0;
    end

    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin
            phase<=BOOT;draft<=0;prior<=0;dest<=0;lane<=0;
        end else case(phase)
            BOOT: phase<=valid ? IDLE : FAULT;
            IDLE: begin
                prior<=code;
                dest<=!sel;
                lane<=0;
                if(!valid) phase<=FAULT;
                else if(stop) begin
                    if(status==1)begin draft<=code+1'b1;phase<=DATA;end
                end else if(can_update)begin
                    draft<=3*child;phase<=DATA;
                end else if(status==0 && issued)begin
                    draft<=code+1'b1;phase<=DATA;
                end else if(status==1 && (hit_l || hit_r))begin
                    draft<=code+1'b1;phase<=DATA;
                    lane<=hit_l ? 2'd1 : 2'd2;
                end
            end
            DATA: if(done) phase<=ATOMIC ? VERIFY : CHECK;
            CHECK: begin
                if(stage=={3'b0,draft} && sel!=dest && persistent=={11'b0,prior})
                    phase<=SWITCH;
                else phase<=FAULT;
            end
            SWITCH: if(done) phase<=VERIFY;
            VERIFY: begin
                if(persistent!={11'b0,draft} || (!ATOMIC && selector!=published))phase<=FAULT;
                else if(lane!=0 && !stop)phase<=FIRE;
                else phase<=IDLE;
            end
            FIRE: phase<=persistent=={11'b0,draft} ? DRAIN : FAULT;
            DRAIN: phase<=IDLE;
            default:phase<=FAULT;
        endcase
    end
endmodule
