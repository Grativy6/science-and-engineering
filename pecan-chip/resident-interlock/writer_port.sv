// Private question interface. Only the resident token pins reach the
// existing detector. Helper bytes feed the separate draft channel. The
// local addressee is sampled when the resident writer leaves reset.
// Controls only: 1 splices a helper token, 2 samples the addressee at HALT,
// 3 keeps the writer live across reload and never demands a cold sample.
// Internal observability pins are for a local bench, not public interface.
module writer_port #(parameter integer CONTROL=0)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,recipient,
    input wire turn,button,owner_live,panel_ok,sample_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    input wire token_valid,halted,trap,input wire [8:0] token_id,
    input wire splice,input wire [8:0] helper_piece,
    output wire [1:0] assigned,output wire can_assign,
    output wire [7:0] draft,resident,
    output wire ready,wr,closed,load_write,bound,
    output wire [18:0] update,
    output wire [5:0] effects,proposal,show,
    output wire [2:0] event_out,stage,phase,flow,
    output wire confirm,writer_reset_n,launch,match_card,submit_cue,
    output wire [1:0] leased
);
    localparam [2:0] REST=0, KEY=1, RUN=2, DRAIN=3, PREP=4, OFFER=5, REVIEW=6, DEAD=7;
    reg [2:0] state;
    assign flow=state;
    wire online=main_ok && bound && owner_live && panel_ok && (|assigned)
        && enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire open=journal==19'h01401;
    wire yes_a=online && policy[1] && !withdraw[1];
    wire yes_b=online && policy[4] && !withdraw[4];
    wire panel_idle=!turn && !button && !set_map;
    wire writer_idle=!token_valid && !halted && !trap;
    wire inactive=online && open && ready && phase==0;
    wire parser_active;
    wire valid_dest=(recipient==1 && yes_a)||(recipient==2 && yes_b);
    assign launch=state==KEY && inactive && turn && !button && !set_map && valid_dest
                    && writer_idle && (!parser_active || CONTROL==3);
    // One live rail per destination. Its own policy can end this turn
    // between samples. A later grant restoration cannot re-arm that rail.
    reg take_a,take_b;
    always @(posedge clk or negedge yes_a)begin
        if(!yes_a)take_a<=0;
        else if(launch)take_a<=recipient==1;
        else if(state==DEAD)take_a<=0;
    end
    always @(posedge clk or negedge yes_b)begin
        if(!yes_b)take_b<=0;
        else if(launch)take_b<=recipient==2;
        else if(state==DEAD)take_b<=0;
    end
    assign leased={take_b,take_a};
    wire live=online && (take_a ^ take_b);
    wire [8:0] delivered=(CONTROL==1 && splice)?helper_piece:token_id;
    // HALT may remain high until the synchronous writer reset has had
    // a full edge. The detector's own clear is independent of that latency.
    assign writer_reset_n=CONTROL==3 ? main_ok : state==RUN && live;
    wire parser_reset_n=CONTROL==3 ? main_ok : main_ok && bound && (|assigned);
    wire begin_frame=launch && (CONTROL!=3 || !parser_active);
    question_frame frame(clk,parser_reset_n,begin_frame,token_valid,halted,trap,
                         delivered,parser_active,match_card);
    wire before_ok=live && open && ready && phase==0 && panel_idle && !trap;
    assign submit_cue=state==RUN && match_card && before_ok;
    wire prepare=state==PREP && before_ok && writer_idle;
    wire offer=state==OFFER && before_ok && writer_idle;
    wire [1:0] command=submit_cue?1:prepare?2:offer?3:0;
    wire [1:0] subject=CONTROL==2 ? recipient:leased;
    wire check_ok=state==REVIEW && live && !turn && !set_map && writer_idle;
    wire card_health=sample_ok && (offer || check_ok);
    // No external proposal port. Preparation requires the entire frame,
    // including STOP and a subsequent HALT on the resident-only pins.
    job_gate gate(.command(command),.choice(2'd2),.subject(subject),.when_code(2'd1),
                  .cue_valid(submit_cue),.sample_ok(card_health),.*);
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)state<=REST;
        else if(!bound)state<=REST;
        else case(state)
          REST:if(inactive && panel_idle && writer_idle)state<=KEY;
          KEY:if(launch)state<=RUN;
              else if(!inactive || !panel_idle || !writer_idle)state<=REST;
          RUN:if(!before_ok)state<=DEAD;
              else if(halted)state<=submit_cue?DRAIN:DEAD;
          DRAIN:state<=before_ok && !token_valid ? PREP:DEAD;
          PREP:state<=prepare?OFFER:DEAD;
          OFFER:state<=offer?REVIEW:DEAD;
          REVIEW:if(!check_ok || phase==6)state<=DEAD;
          default:state<=DEAD;
        endcase
    end
endmodule
