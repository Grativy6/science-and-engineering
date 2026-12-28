// A new slot format for two recipients and three fixed effects per recipient.
// Input metadata is local. The external helper owns neither input nor approval.
// Index per recipient: 1 perform blink, 2 ask question, 3 show instructions.
// Slot codes 0 and 4 are invalid. One grant belongs to exactly one pair.
module roles #(parameter integer STYLE=0,FAULT=0)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,approve,owner_live,
    input wire [5:0] policy,withdraw,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    output wire [7:0] draft,output wire ready,wr,
    output wire [18:0] update,output wire [5:0] effects,
    output wire [2:0] event_out,
    output wire closed,load_write,bound,output wire [5:0] proposal,
    output wire [7:0] resident,output wire [2:0] stage
);
    function automatic [5:0] select_one(input [2:0] code);
        case(code)
            1:select_one= 1; 2:select_one= 2; 3:select_one= 4;
            5:select_one= 8; 6:select_one=16; 7:select_one=32;
            default:select_one=0;
        endcase
    endfunction
    wire [1:0] selected=resident[{choice,1'b0}+:2];
    wire [2:0] next_pair={subject[1],selected};
    wire [2:0] target;
    wire prepared;
    wire active=bound && ready;
    wire emit=active && command==3 && prepared;
    wire [2:0] slot=journal[18:16];
    wire [5:0] current=select_one(target),incoming=select_one(next_pair);
    wire attributed=subject==1 || subject==2;
    wire historical=when_code==2 && FAULT!=2;
    wire is_now=when_code==1 || (FAULT==2 && when_code==2) || FAULT==8;
    wire new_cue=command==1 && !historical;
    wire [5:0] veto=FAULT==3 ? {6{|withdraw}} : FAULT==4 ? 6'd0 : withdraw;
    wire legal=cue_valid && is_now && attributed && selected!=0 &&
               owner_live && !(|(veto & incoming));
    wire still_live=owner_live && !(|(veto & current));
    // Both encodings freeze the selected address through retirement and release.
    // A true quote does not overwrite local work. A real veto remains live.
    generate if(STYLE==0)begin: packed_state
        localparam [3:0] COLD=0, EMPTY=4;
        reg [3:0] state;
        assign target=state[2:0];
        assign prepared=state[3] && target[1:0]!=0;
        always @(posedge clk or negedge main_ok)begin
            if(!main_ok)state<=COLD;
            else if(!bound)state<=COLD;
            else if(ready)begin
                if(state==COLD)begin
                    if(!approve && command==0)state<=EMPTY;
                end else if(new_cue)state<=legal?{1'b0,next_pair}:EMPTY;
                else if(!still_live)state<=EMPTY;
                else if(command==2 && target[1:0]!=0)state[3]<=1;
            end
        end
    end else begin: separate
        reg [2:0] saved;
        reg [1:0] status;
        assign target=saved;
        assign prepared=status==3;
        always @(posedge clk or negedge main_ok)begin
            if(!main_ok)begin status<=0;saved<=0;end
            else if(!bound)status<=0;
            else if(ready)begin
                if(!status)begin if(!approve && command==0)status<=1;end
                else if(new_cue)begin
                    if(legal)begin status<=2;saved<=next_pair;end
                    else status<=1;
                end else if(!still_live)status<=1;
                else if(command==2 && status==2)status<=3;
            end
        end
    end endgenerate
    // Broken control 1 collapses "tell me how" and "do it" into help.
    wire [2:0] help_bits=target[2]?policy[5:3]:policy[2:0];
    wire any_help=target[0] && (help_bits[0] || help_bits[2]);
    wire same_help=target[2]==slot[2] && target[0] && slot[0];
    wire same_slot=target==slot || (FAULT==1 && same_help) ||
                   (FAULT==5 && target[1:0]==slot[1:0]);
    wire allowed=|(policy & current) || (FAULT==1 && any_help);
    wire scoped_live=still_live && same_slot && allowed;
    wire internal_write,fire;
    wire [1:0] internal_action;
    wire [15:0] internal_word;
    wire [1:0] local_input={1'b0,emit};
    wire [15:0] word_q=journal[15:0];
    // Only this new-format decoder can see the internal one-use strobe.
    interlock #(.ENROLLED_IMAGE(8'he4)) chip(
        .owner_live(scoped_live),.approve(approve || (FAULT==6 && emit)),
        .durable(durable&&same_slot),.wr(internal_write),.wdata(internal_word),
        .blink(fire),.action(internal_action),.*);
    assign proposal=internal_action==1 ? current:0;
    assign wr=internal_write && same_slot;
    assign update=wr ? {slot,internal_word}:0;
    assign effects=fire ? (FAULT==7?incoming:current) : 0;
endmodule
