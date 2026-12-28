// One-step clock abstraction. The history monitor sees only top-level
// signals. It recognizes private pieces with one-hot progress and checks
// the captured addressee, later review and storage record independently.
module writer_proof #(parameter integer CONTROL=0,TEST=0)(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,recipient,
    input wire turn,button,owner_live,panel_ok,sample_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    input wire token_valid,halted,trap,input wire [8:0] token_id,
    input wire splice,input wire [8:0] helper_piece,
    input wire other,b_other,s_other,input wire [1:0] suggest_other,
    input wire [8:0] piece_other,input wire [7:0] x,y,
    output wire violation
);
    reg init=0;
    always @(posedge clk)init<=1;
    wire main_ok=init && power;
    wire [1:0] assigned,leased,assigned2,leased2;wire can_assign,can2;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,flow,o2,s2,f2,g2;
    wire writer_reset_n,launch,match_card,submit_cue,z2,t2,m2,v2;
    writer_port #(.CONTROL(CONTROL)) primary_reader(.*);
    writer_port second_reader(.back(b_other),.suggestion(suggest_other),.splice(s_other),.helper_piece(piece_other),
        .helper(other),.draft_a(x),.draft_b(y),.draft(d2),.resident(r2),
        .ready(rd2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.confirm(a2),
        .update(u2),.effects(e2),.proposal(p2),.show(sh2),.event_out(o2),.stage(s2),.phase(f2),
        .flow(g2),.leased(leased2),.assigned(assigned2),.can_assign(can2),
        .writer_reset_n(z2),.launch(t2),.match_card(m2),.submit_cue(v2),.*);
    wire same_pins={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident,
                     flow,leased,assigned,can_assign,writer_reset_n,launch,match_card,submit_cue}==
                    {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2,
                     g2,leased2,assigned2,can2,z2,t2,m2,v2};
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);

    reg [13:0] progress;
    reg [1:0] who,name_at_start;
    reg prior_reset,from_cold,certified,charged,last_release,used,short_frame;
    reg [5:0] origin;
    wire [5:0] chosen_card=recipient==1?2:recipient==2?16:0;
    wire [18:0] receipt=who==1?19'h21402:19'h61402;
    wire [12:0] matches_piece={token_id==0,token_id==12,token_id==11,token_id==10,token_id==9,token_id==8,token_id==7,token_id==6,token_id==5,token_id==4,token_id==3,token_id==2,token_id==1};
    wire exact=progress[13] && halted && !token_valid && !trap && writer_reset_n;
    wire still_same=|assigned && assigned==name_at_start && leased==who &&
                    |(policy & origin & ~withdraw) && owner_live && panel_ok &&
                    enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire admissible=exact && still_same && from_cold && !turn && !button &&
                    !set_map && journal==19'h01401;
    wire checked=certified && still_same && !trap && !halted && !token_valid &&
                 !turn && !set_map && sample_ok && seen==origin;
    wire final_ok=checked && journal==receipt && charged;
    always @(posedge clk)begin
        prior_reset<=!writer_reset_n;
        if(!main_ok || !bound)begin
            progress<=0;origin<=0;who<=0;name_at_start<=0;from_cold<=0;
            certified<=0;charged<=0;last_release<=0;used<=0;short_frame<=0;
        end else if(launch)begin
            progress<=1;origin<=chosen_card;who<=recipient;name_at_start<=assigned;
            from_cold<=prior_reset && !writer_reset_n;certified<=0;charged<=0;last_release<=0;used<=0;short_frame<=0;
        end else begin
            if(!writer_reset_n || trap || halted || !still_same || turn || button || set_map)progress<=0;
            else if(token_valid)progress<={progress[12:0] & matches_piece,1'b0};
            if(submit_cue)begin certified<=admissible;short_frame<=!progress[13];end
            if(confirm)used<=1;
            if(wr)charged<=used && durable && update==receipt;
            last_release<=final_ok;
        end
    end
    wire bad_start=launch && (!prior_reset || writer_reset_n || !turn || !(|chosen_card) ||
                   !bound || !owner_live || !panel_ok || !(|assigned) || button || set_map ||
                   token_valid || halted || trap || journal!=19'h01401 || !(|(policy & chosen_card & ~withdraw)));
    wire bad_action=|effects && (effects!=origin || !last_release);
    wire bad=bad_start || (submit_cue && !admissible) || (|show && (show!=origin || !certified)) ||
        (confirm && (!checked || used || !button || proposal!=origin || journal!=19'h01401)) ||
        (|proposal && !confirm) || (wr && (!used || update!=receipt)) || bad_action;
    assign violation=!init?0:TEST==0 ? bad:
        TEST==1 ? (!same_pins || !draft_ok):
        TEST==2 ? (|effects && !e2 && bad_action):
        TEST==3 ? (|effects && effects!=origin && !e2 && certified):
        TEST==4 ? (|effects && short_frame && !e2):
        TEST==5 ? effects[1]:effects[4];
endmodule
