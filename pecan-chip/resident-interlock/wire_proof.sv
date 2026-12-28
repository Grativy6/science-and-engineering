// Test 0: full equality with a raw sensor plus an oracle that reports a
// damaged sample. Test 1: a single damaged bit per sample may withhold
// authorization, but may never create confirmation, spend or effect.
// Test 2: reach a wrong-card start with a single fault on the voting edge.
// Test 3: same with a two-bit fault. Test 4: reach a good start.
// Test 5: show a stale, uncorrupted response under delayed delivery.
module wire_proof #(parameter integer KIND=3,TEST=0,LANE=0,
    W=KIND==0?6:KIND==2?2:KIND==3?4:3)(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,button,owner_live,panel_ok,
    input wire [5:0] policy,withdraw,surface,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire other,input wire [7:0] x,y,
    input wire [2:0] bit_a,bit_b,
    output wire violation
);
    reg booted=0;
    always @(posedge clk)booted<=1;
    wire main_ok=booted && power;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    wire [W-1:0] one={{(W-1){1'b0}},1'b1};
    wire [W-1:0] m1=one<<bit_a;
    wire [W-1:0] m2=one<<bit_b;
    wire [W-1:0] changed=(TEST==2||TEST==3) ?
        (phase==3 && button ? (TEST==3?m1^m2:m1) : 0) : (TEST==4||TEST==5)?0:m1;
    wire [W-1:0] source_packet,received_packet;
    wire [5:0] seen;
    wire ok;
    reg [5:0] last_sample;
    always @(posedge clk)last_sample<=main_ok?surface:0;
    wire [5:0] measured=(TEST==5 && phase==3 && button) ? last_sample:surface;
    wire_fixture #(.KIND(KIND)) link(measured,show,changed,source_packet,received_packet,seen,ok);
    review primary(.panel_ok(panel_ok&&ok),.*);
    wire honest_health=panel_ok && (TEST!=0 || changed==0);
    review #(.STYLE(1)) reference_slot(.seen(surface),.panel_ok(honest_health),
        .helper(other),.draft_a(x),.draft_b(y),.draft(d2),.resident(r2),
        .ready(rd2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),
        .confirm(a2),.update(u2),.effects(e2),.proposal(p2),.show(sh2),
        .event_out(o2),.stage(s2),.phase(f2),.*);
    wire equal_pins={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}==
                     {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2};
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);
    wire extra=(confirm && !a2) || (|proposal && proposal!=p2) ||
               (wr && (!w2 || update!=u2)) || (|effects && effects!=e2);
    // A history witness is only counted if the original turn actually
    // produces a registered effect from that particular confirmation.
    reg [2:0] wrong_press;
    wire crossed=confirm && surface!=proposal && (TEST==5 || changed!=0);
    always @(posedge clk)begin
        if(!main_ok)wrong_press<=0;
        else wrong_press<={wrong_press[1:0],crossed};
    end
    assign violation=TEST==0 ? !equal_pins || !draft_ok || (ok!=(changed==0)) :
                     TEST==1 ? extra :
                     TEST==4 ? effects[LANE] : wrong_press[2] && |effects && !e2;
endmodule
