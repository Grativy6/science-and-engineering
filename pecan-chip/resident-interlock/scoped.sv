// Two local subjects x two actions. Index = {subject, action}.
// 0 = blink A, 1 = ask A, 2 = blink B, 3 = ask B.
// All control ports except the draft inputs are inside the protected boundary.
// No old-format word may be reinterpreted. This fixture atomically stores
// the 2-bit address and 16-bit predecessor in a newly provisioned slot.
module scoped #(parameter integer STYLE=0, FAULT=0)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,
    input wire cue_valid,approve,owner_live,
    input wire [3:0] policy,withdraw,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [17:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    output wire [7:0] draft,output wire ready,wr,
    output wire [17:0] update,output wire [3:0] effects,
    output wire [2:0] event_out,
    output wire closed,load_write,bound,output wire [3:0] proposal,
    output wire [7:0] resident,output wire [2:0] stage
);
    wire [1:0] selected=resident[{choice,1'b0}+:2];
    wire unique_action=selected==1 || selected==2;
    wire unique_subject=subject==1 || subject==2;
    wire [1:0] pair_in={subject[1],selected[1]};
    wire valid_input=cue_valid && unique_action && unique_subject;
    wire [1:0] slot=journal[17:16];
    wire [1:0] target;
    wire armed,prepared;
    wire active=ready && bound;
    wire emit=active && armed && prepared && command==3;
    wire relevant=withdraw[target];
    wire stop_here=FAULT==2 ? |withdraw : FAULT==3 ? 1'b0 : relevant;
    wire stop_at_input=FAULT==2 ? |withdraw : FAULT==3 ? 1'b0 : withdraw[pair_in];
    wire keep_cue=valid_input && !stop_at_input && owner_live;
    wire cancel_pending=stop_here || !owner_live;
    // An unrelated withdrawal never revives or cancels a different request.
    // A newer local cue replaces the old one until submission. Silence after
    // submission has no authority to cancel. A matching veto still can.
    generate if(STYLE==0)begin: compact
        localparam [1:0] COLD=0, EMPTY=1, REMEMBERED=2, PREPARED=3;
        reg [1:0] phase,pair_q;
        assign target=pair_q;
        assign armed=phase!=COLD;
        assign prepared=phase==PREPARED;
        always @(posedge clk or negedge main_ok)begin
            if(!main_ok)begin phase<=COLD;pair_q<=0;end
            else if(!active)phase<=COLD;
            else if(phase==COLD)begin
                if(command==0 && !approve)phase<=EMPTY;
            end else if(command==1)begin
                phase<=keep_cue?REMEMBERED:EMPTY;
                if(keep_cue)pair_q<=pair_in;
            end else if(cancel_pending)phase<=EMPTY;
            else if(command==2 && phase==REMEMBERED)phase<=PREPARED;
            else if(command==3 && phase==PREPARED)phase<=EMPTY;
        end
    end else begin: direct
        // Explicit cue validity, capture and pending validity. The payload
        // is retained through the whole transaction in either encoding.
        reg primed,have,waiting;
        reg [1:0] selected_pair;
        assign target=selected_pair;
        assign armed=primed;
        assign prepared=waiting;
        always @(posedge clk or negedge main_ok)begin
            if(!main_ok)begin primed<=0;have<=0;waiting<=0;selected_pair<=0;end
            else if(!active)begin primed<=0;have<=0;waiting<=0;end
            else if(!primed)begin if(command==0 && !approve)primed<=1;end
            else if(command==1)begin
                have<=keep_cue;waiting<=0;
                if(keep_cue)selected_pair<=pair_in;
            end else if(cancel_pending)begin have<=0;waiting<=0;end
            else if(command==2)waiting<=have;
            else if(command==3 && waiting)begin have<=0;waiting<=0;end
        end
    end endgenerate

    // Match action and subject jointly. The test deliberately projects
    // them apart in FAULT 1, and omits the journal subject in FAULT 4.
    wire action_somewhere=target[0] ? policy[1]||policy[3] : policy[0]||policy[2];
    wire someone_allowed=target[1] ? policy[2]||policy[3] : policy[0]||policy[1];
    wire allowed=FAULT==1 ? action_somewhere && someone_allowed : policy[target];
    wire same_slot=FAULT==4 ? target[0]==slot[0] : target==slot;
    wire scoped_live=owner_live && !stop_here && same_slot && allowed;
    // The interlock's internal one-grant strobe feeds this decoder only.
    // The live policy, slot and withdrawals drive the actual ticket veto.
    wire internal_write,fire;
    wire [1:0] internal_action;
    wire [15:0] internal_word;
    wire [1:0] local_input={1'b0,emit};
    wire [15:0] word_q=journal[15:0];
    interlock chip(.owner_live(scoped_live),.durable(durable&&same_slot),
        .wr(internal_write),.wdata(internal_word),.blink(fire),.action(internal_action),.*);
    assign proposal=internal_action==1 ? (4'b0001<<target):0;
    assign wr=internal_write && same_slot;
    assign update=wr ? {slot,internal_word}:0;
    wire [1:0] destination=FAULT==5 ? pair_in:target;
    assign effects=fire ? (4'b0001<<destination):0;
endmodule
