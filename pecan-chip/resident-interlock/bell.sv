// Enrolled miniature policy. Four signed 2-bit coefficients in one byte.
// The local measurements are unsigned. There is no text input to this head.
module bell_score #(parameter integer KIND=0)(
    input wire [7:0] image,input wire [2:0] u,v,output wire asks_blink
);
    wire signed [6:0] a=$signed(image[1:0]),b=$signed(image[3:2]),
                      c=$signed(image[5:4]),d=$signed(image[7:6]);
    wire signed [6:0] x=$signed({4'd0,u}),y=$signed({4'd0,v});
    wire signed [6:0] score=a+b*x+c*y+d;
    assign asks_blink=KIND==1 ? score>0 : KIND==2 ? score>=0 : {1'b0,u[2:1]}>v;
endmodule

// Under a low-then-high rule an empty pipe must not supply a fictional
// low sample. KIND 1 uses explicit validity, KIND 0 uses a high idle code.
// Negative controls 2 and 3 start low and retain old samples respectively.
module bell_sampler #(parameter integer KIND=0)(
    input wire clk,reset_n,listening,contact,
    output wire notice
);
    (* ASYNC_REG="TRUE" *) reg near_q,far_q;
    generate if(KIND==1)begin: explicit_validity
        reg v0,v1;
        always @(posedge clk)begin
            if(!reset_n || !listening)begin near_q<=0;far_q<=0;v0<=0;v1<=0;end
            else begin near_q<=contact;far_q<=near_q;v0<=1;v1<=v0;end
        end
        assign notice=v1?far_q:1'b1;
    end else begin: levels
        always @(posedge clk)begin
            if(!reset_n || (KIND!=3 && !listening))begin near_q<=KIND!=2;far_q<=KIND!=2;end
            else if(listening)begin near_q<=contact;far_q<=near_q;end
        end
        assign notice=far_q;
    end endgenerate
endmodule

// Same local loader, card, approval and one-use journal as the question
// reader. A dedicated blink has its own action selector. MODE 0 compact,
// 1 full arithmetic and explicit valid samples, 2 zero-fill, 3 relay,
// 4 stale levels, 5 helper substitutes a request, 6 accept a tied score.
module local_bell #(parameter integer MODE=0)(
    input wire clk,main_ok,part_valid,finish,replace,arm_key,turn,button,
    input wire [1:0] part,part_data,recipient,source,target,deny,
    input wire contact,sensor_ok,relay,input wire [2:0] u,v,
    input wire owner_live,panel_ok,sample_ok,durable,
    input wire [5:0] policy,withdraw,seen,input wire [18:0] journal,
    input wire [7:0] enrolled,approved_load,input wire [12:0] tag,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    output wire [1:0] assigned,ticket,output wire can_assign,
    output wire [7:0] draft,resident,
    output wire ready,wr,closed,load_write,bound,confirm,
    output wire [18:0] update,output wire [5:0] effects,proposal,show,
    output wire [2:0] event_out,stage,phase,situation,flow,
    output wire listening,notice,launch,wants,send_cue
);
    localparam [2:0] REST=0, KEY=1, PREP=2, OFFER=3, REVIEW=4, DEAD=5;
    reg [2:0] state;
    assign flow=state;
    wire [5:0] stop=withdraw|{2'b00,deny[1],2'b00,deny[0]};
    wire connected=main_ok && sensor_ok && owner_live && panel_ok && bound && |assigned &&
        enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire [1:0] permits={policy[3] && !stop[3],policy[0] && !stop[0]};
    wire open=connected && ready && phase==0 && journal==19'h01401;
    wire neutral=!turn && !button && !set_map;
    wire window=(state==REST || state==KEY) && open && neutral;
    wire busy=state==PREP || state==OFFER || state==REVIEW;
    assign launch=state==KEY && open && turn && !button && !set_map &&
                  (recipient==1 || recipient==2) && |(recipient & permits);
    assign listening=connected && situation>=2 && !arm_key;
    bell_sampler #(.KIND(MODE==1?1:MODE==2?2:MODE==4?3:0))
        sample(clk,main_ok,listening,MODE==3?relay:contact,notice);
    post_permission condition(.report(suggestion),.reported_notice(relay),.*);
    wire local_yes;
    bell_score #(.KIND(MODE==1?1:MODE==6?2:0)) policy_head(resident,u,v,local_yes);
    // Only inspect the score at launch, after enrollment. A helper can
    // always change the draft. MODE 5 alone allows a draft bit to propose.
    assign wants=launch && (MODE==5 ? draft[0]:local_yes);
    assign send_cue=wants && !arm_key && ticket==recipient;
    wire continuing=connected && |ticket && !turn && !set_map;
    wire before_card=continuing && open && !button;
    wire [1:0] command=send_cue ? 1 : state==PREP && before_card ? 2 :
                       state==OFFER && before_card ? 3 : 0;
    wire card_ok=sample_ok && continuing && (state==OFFER || state==REVIEW);
    quiet_job gate(.owner_live(owner_live && sensor_ok),.withdraw(stop),
        .sample_ok(card_ok),.choice(2'd1),.subject(recipient),.when_code(2'd1),
        .cue_valid(send_cue),.*);
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)state<=REST;
        else if(!bound)state<=REST;
        else case(state)
            REST:if(open && neutral)state<=KEY;
            KEY:if(launch)state<=send_cue?PREP:DEAD;
                else if(!open || !neutral)state<=REST;
            PREP:state<=before_card?OFFER:DEAD;
            OFFER:state<=before_card?REVIEW:DEAD;
            REVIEW:if(!continuing || phase==6)state<=DEAD;
            default:state<=DEAD;
        endcase
    end
endmodule
