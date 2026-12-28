// Compare all outward pins on every sampled cycle. The private cue and
// pending payloads may be different. Boot forces one initial reset.
// USE=0 compares two implementations under the same controls.
// USE=1 asks only about the lamp. USE=2 asks if a blink is reachable.
// USE=3 gives one helper arbitrary alternative data and selection, checks
// all other outward pins, and separately checks both selected drafts.
// USE=4 compares two different cue histories followed by a shared reload.
module echo_pair #(parameter integer LEFT=3,RIGHT=4,USE=0)(
    input wire clk,power,replace,part_valid,finish,join_now,
    input wire [1:0] part,part_data,command,other_command,
    input wire feature,other_feature,approve,owner_live,durable,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [15:0] word_q,
    input wire helper,other_helper,input wire [7:0] draft_a,draft_b,other_a,other_b,
    output wire violation
);
    reg booted=0,joined=0;
    wire main_ok=booted && power;
    always @(posedge clk)begin
        booted<=1;
        if(!main_ok)joined<=0;
        else if(join_now && replace)joined<=1;
    end
    wire split=USE==4 && !joined;
    wire [7:0] draft,resident,draft2,resident2;
    wire ready,wr,blink,closed,load_write,bound;
    wire ready2,wr2,blink2,closed2,load_write2,bound2;
    wire [15:0] wdata,wdata2;
    wire [1:0] action,action2;
    wire [2:0] event_out,stage,event_out2,stage2;
    wire select_b=USE==3 ? other_helper:helper;
    wire [7:0] da=USE==3 ? other_a:draft_a;
    wire [7:0] db=USE==3 ? other_b:draft_b;
    queue_port #(.MODE(LEFT)) a(.*);
    queue_port #(.MODE(RIGHT)) b(
        .command(split?other_command:command),.feature(split?other_feature:feature),
        .helper(select_b),.draft_a(da),.draft_b(db),.draft(draft2),.resident(resident2),
        .ready(ready2),.wr(wr2),.wdata(wdata2),.blink(blink2),.closed(closed2),
        .load_write(load_write2),.bound(bound2),.action(action2),
        .event_out(event_out2),.stage(stage2),.*);
    wire same={ready,wr,wdata,blink,event_out,closed,load_write,bound,action,resident,stage}==
             {ready2,wr2,wdata2,blink2,event_out2,closed2,load_write2,bound2,action2,resident2,stage2};
    wire drafts_ok=(draft==(helper?draft_b:draft_a)) && (draft2==(select_b?db:da));
    assign violation=USE==2 ? blink :
                     USE==1 ? blink!=blink2 :
                     USE==4 ? joined && !same :
                     !same || !drafts_ok || (USE!=3 && draft!=draft2);
endmodule
