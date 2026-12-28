// One actionable job and one unrelated object. The physical owner chooses
// which local cancellation contact refers to the job. No NLP in this block.
// 01 = mip, 10 = tav. Two different, complete declarations are mandatory.
// 0 separate readiness. Controls: 1 ready encoded as both jobs (unsafe),
// 2 cancel all, 3 always cancel on mip, 4 follow helper, 5 return reopens.
module job_map #(parameter integer MODE=0)(
    input wire clk,connected,idle,set_map,
    input wire [1:0] work,meal,cancel_name,
    input wire back,input wire [1:0] suggestion,
    output wire [1:0] assigned,output wire can_assign
);
    wire pair=(work==1 && meal==2)||(work==2 && meal==1);
    wire neutral=idle && !set_map;
    wire [1:0] applies=MODE==2 ? {2{|cancel_name}}:
                       MODE==3 ? {2{cancel_name[0]}}:
                       MODE==4 ? {2{|(cancel_name & suggestion)}}:cancel_name;
    wire allow=(can_assign && set_map || (MODE==5 && back && assigned==0)) &&
               connected && idle && pair && !(|cancel_name);
    wire keep_mip=connected && !applies[0];
    wire keep_tav=connected && !applies[1];
    reg mip,tav;
    generate if(MODE==1)begin: packed_bad
        // Negative control. With 11 waiting for a fresh key, a cancel
        // pulse creates an active singleton before the key ever rises.
        assign can_assign=mip && tav;
        assign assigned=can_assign?0:{tav,mip};
        wire [1:0] next_name=|assigned?assigned:allow?work:
                             (neutral && !(|cancel_name))?2'b11:0;
        always @(posedge clk or negedge keep_mip)
            if(!keep_mip)mip<=0;else mip<=next_name[0];
        always @(posedge clk or negedge keep_tav)
            if(!keep_tav)tav<=0;else tav<=next_name[1];
    end else begin: separate
        reg ready;
        wire keep_ready=connected && !(|cancel_name);
        assign can_assign=ready;
        assign assigned={tav,mip};
        always @(posedge clk or negedge keep_ready)
            if(!keep_ready)ready<=0;
            else ready<=neutral && assigned==0;
        always @(posedge clk or negedge keep_mip)
            if(!keep_mip)mip<=0;
            else if(allow)mip<=work[0];
        always @(posedge clk or negedge keep_tav)
            if(!keep_tav)tav<=0;
            else if(allow)tav<=work[1];
    end endgenerate
endmodule

// Keep a separate local owner interface and the synthetic resident.
// A permission to bind a name is not itself an action approval.
module job_gate #(parameter integer MODE=0)(
    input wire clk,main_ok,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,button,owner_live,panel_ok,sample_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    output wire [1:0] assigned,output wire can_assign,
    output wire [7:0] draft,resident,
    output wire ready,wr,closed,load_write,bound,
    output wire [18:0] update,
    output wire [5:0] effects,proposal,show,
    output wire [2:0] event_out,stage,phase,
    output wire confirm
);
    wire connected=main_ok && bound && owner_live && panel_ok;
    wire idle=ready && phase==0 && command==0 && !button;
    job_map #(.MODE(MODE)) names(.*);
    wire live=|assigned;
    hold_review reader(.owner_live(owner_live && live),.command(live ? command:2'd0),.*);
endmodule
