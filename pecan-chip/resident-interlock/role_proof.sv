// Three independent properties. TEST 0 is a one-hot execution monitor
// with free live controls and either G1 word, TEST 1 compares encodings
// and helper changes with arbitrary words, TEST 2 is a live-effect witness.
module role_proof #(parameter integer FAULT=0,TEST=0,ROUTE=0)(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,approve,owner_live,
    input wire [5:0] policy,withdraw,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] memory,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire other,input wire [7:0] x,y,
    output wire violation
);
    reg booted=0;
    always @(posedge clk) booted<=1;
    wire main_ok=booted && power;
    wire [18:0] journal=TEST==1 ? memory : {memory[18:16],memory[0]?16'h1401:16'h1402};
    wire [7:0] draft,resident,d2,r2;
    wire ready,wr,closed,load_write,bound,ok2,w2,c2,l2,b2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,e2,p2;
    wire [2:0] event_out,stage,o2,s2;
    roles #(.FAULT(FAULT)) real_slot(.*);
    roles #(.STYLE(1)) full_slot(.helper(other),.draft_a(x),.draft_b(y),
        .draft(d2),.resident(r2),.ready(ok2),.wr(w2),.closed(c2),.load_write(l2),
        .bound(b2),.update(u2),.effects(e2),.proposal(p2),.event_out(o2),.stage(s2),.*);
    wire match={ready,wr,closed,load_write,bound,update,effects,proposal,event_out,stage,resident}==
               {ok2,w2,c2,l2,b2,u2,e2,p2,o2,s2,r2};
    wire paths=draft==(helper?draft_b:draft_a) && d2==(other?y:x);

    // The monitor uses an independent 6-way relation with one bit per
    // pair and never consults the writer's internal encoding.
    wire [5:0] cue={
        subject==2 && choice==3, subject==2 && choice==2, subject==2 && choice==1,
        subject==1 && choice==3, subject==1 && choice==2, subject==1 && choice==1};
    wire [5:0] addressed={
        memory[18:16]==7,memory[18:16]==6,memory[18:16]==5,
        memory[18:16]==3,memory[18:16]==2,memory[18:16]==1};
    wire [5:0] keep=owner_live ? ~withdraw:6'b0;
    reg fresh;
    reg [5:0] last_cue,queue,accepted,committed,launched;
    wire [5:0] offered=ready && bound && fresh && command==3 ? queue:0;
    wire identifiers=bound && enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire [5:0] live=identifiers ? addressed & policy & keep:0;
    wire write_expected=main_ok && memory[0] && |(accepted & addressed);
    wire [18:0] word_expected=write_expected ? {memory[18:16],16'h1402}:0;
    always @(posedge clk)begin
        if(!main_ok || !bound || !ready)begin
            fresh<=0;last_cue<=0;queue<=0;
        end else if(!fresh)begin
            if(!approve && command==0)fresh<=1;
        end else if(command==1 && when_code!=2)begin
            last_cue<=cue_valid && when_code==1 ? cue & keep:0;
            queue<=0;
        end else begin
            last_cue<=last_cue & keep;
            case(command)
                2:queue<=last_cue & keep;
                3:queue<=0;
                default:queue<=queue & keep;
            endcase
        end
        if(!main_ok)begin
            accepted<=0;committed<=0;launched<=0;
        end else begin
            accepted<=approve && memory[0] ? offered & live:0;
            committed<=durable && memory[0] ? accepted & live:0;
            launched<=!memory[0] ? committed & live:0;
        end
    end
    wire wrong=(proposal!=offered || wr!=write_expected || update!=word_expected ||
        effects!=(main_ok?launched:0) || (bound && resident!=8'he4));
    assign violation=TEST==1 ? (!match || !paths) :
                     TEST==2 ? effects[ROUTE] :
                     TEST==3 ? effects!=(main_ok?launched:0) : wrong;
endmodule
