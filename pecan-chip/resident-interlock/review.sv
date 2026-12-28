// A trusted local preview for a single freshly provisioned G1 opportunity.
// G1 initially has no selected pair. The protected commit stores the pair
// and retired word together. Different format from the earlier role bench.
// CLOCKS is the number of review samples, including blank and acknowledge.
// STYLE 0 reuses the locked resident proposal. STYLE 1 copies the route.
// FAULT 1 follows an overwrite under a stale preview. 2 checks presence only.
// 3 accepts held buttons. 4 skips blank. 5 ignores display loss after approval.
// 6 ignores expiry. 7 accepts display feedback as the vote.
module review #(parameter integer CLOCKS=8,STYLE=0,FAULT=0)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,button,owner_live,panel_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    output wire [7:0] draft,resident,
    output wire ready,wr,closed,load_write,bound,
    output wire [18:0] update,
    output wire [5:0] effects,proposal,show,
    output wire [2:0] event_out,stage,phase,
    output wire confirm
);
    localparam [2:0] COLLECT=0, BLANK=1, PRESENT=2, ARM=3, SEAL=4, VERIFY=5, OVER=6;
    localparam integer W=$clog2(CLOCKS);
    localparam [W-1:0] LAST=W'(CLOCKS-1);
    reg [2:0] state,copy;
    reg [W-1:0] age;
    assign phase=state;
    function automatic [5:0] bits(input [2:0] id);
        case(id)
            1:bits=1;2:bits=2;3:bits=4;5:bits=8;6:bits=16;7:bits=32;
            default:bits=0;
        endcase
    endfunction

    wire [2:0] prepared_pair;
    wire [2:0] displayed=(STYLE==1 || FAULT==1)?copy:prepared_pair;
    wire [2:0] selected=FAULT==1 ? prepared_pair:displayed;
    wire [5:0] initial_mask=bits(prepared_pair);
    wire [5:0] view=bits(displayed);
    wire open_slot=journal==19'h01401;
    wire identity=enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire healthy=main_ok && bound && owner_live && identity && panel_ok;
    wire reviewing=state==BLANK || state==PRESENT || state==ARM;
    wire after_vote=state==SEAL || state==VERIFY;
    wire change=command==3 || command==2 || (command==1 && when_code!=2);
    wire begin_offer=state==COLLECT && ready && command==3;
    wire qualified=healthy && open_slot && |(initial_mask & policy & ~withdraw);
    wire changed=(FAULT!=1 && change);
    wire intact=healthy && !changed && |(view & policy & ~withdraw) &&
                (FAULT==1 || prepared_pair==displayed);
    wire visible=state==PRESENT || state==ARM || after_vote;
    assign show=(visible && main_ok && bound)?view:0;
    wire acknowledged=FAULT==2 ? |seen : seen==view && |view;
    wire early=button && FAULT!=3;
    wire ok_to_review=reviewing && intact && ready && open_slot;
    wire pressed=button || FAULT==7;
    assign confirm=state==ARM && ok_to_review && acknowledged && pressed && |initial_mask;

    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin state<=COLLECT;age<=0;copy<=0;end
        else if(!bound)begin state<=COLLECT;age<=0;copy<=0;end
        else case(state)
          COLLECT:if(begin_offer)begin
              copy<=prepared_pair;age<=0;
              state<=qualified && !early ? (FAULT==4 ? PRESENT:BLANK):OVER;
          end
          BLANK,PRESENT,ARM:begin
              age<=age+1'b1;
              if(!ok_to_review)state<=OVER;
              else if(confirm)state<=SEAL;
              else if(age==LAST && FAULT!=6)state<=OVER;
              else case(state)
                BLANK:if(early)state<=OVER;else if(seen==0)state<=PRESENT;
                PRESENT:if(early || (|seen && !acknowledged))state<=OVER;
                        else if(acknowledged)state<=ARM;
                ARM:if(!acknowledged)state<=OVER;
                default:state<=OVER;
              endcase
          end
          SEAL:state<=VERIFY;
          default:state<=OVER;
        endcase
    end
    wire forward_stream=(state==COLLECT || (FAULT==1 && reviewing)) && command!=3;
    wire [1:0] cmd=confirm ? 2'd3:forward_stream ? command:2'd0;
    // A write can only retire the still-open G1 under the address that
    // was approved. At verification the actual durable header is checked.
    // The chosen route stays on the ticket until verification completes.
    // At the release edge, a mismatched header forces the inactive word
    // zero, which cannot equal the required post-commit word 1402.
    // The memory's output transition must never drive an async withdrawal.
    wire header_bad=state==VERIFY && journal[18:16]!=selected;
    wire [18:0] inside_word={selected,header_bad?16'h0000:journal[15:0]};
    wire [18:0] inner_data;
    wire inner_write;
    wire intact_display=FAULT==5 ? owner_live : intact && acknowledged;
    wire owner_ok=owner_live && (!after_vote || intact_display);
    assign wr=state==SEAL && open_slot && inner_write;
    assign update=wr ? inner_data:0;
    roles_tap worker(.command(cmd),.approve(confirm),.owner_live(owner_ok),
        .journal(inside_word),.durable(durable && wr),
        .wr(inner_write),.update(inner_data),.*);
endmodule
