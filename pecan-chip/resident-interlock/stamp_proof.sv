// A disciplined, clocked channel. Any return can come from any of the
// previous 2^K-1 sampled words or the current one. The line history is
// intentionally NOT cleared by power loss. A bit flip can occur as well.
// TEST 0 matches direct reading + invalid notice. 1 forbids extra actions.
// TEST 2 seeks a false press by combining faults. TEST 3 seeks delay alone.
// TEST 4 positive reachability. TEST 5 proves the weaker exclusive model.
module stamp_proof #(parameter integer K=1,MODE=0,TEST=0,LANE=0,
    W=MODE==1?4:K+4,D=(1<<K)-1)(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,button,owner_live,panel_ok,
    input wire [5:0] policy,withdraw,surface,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire other,input wire [7:0] x,y,
    input wire [K-1:0] age,
    input wire [2:0] line,
    output wire violation
);
    reg booted=0;
    always @(posedge clk)booted<=1;
    wire main_ok=booted && power;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    wire [W-1:0] sent,packet;
    wire sample_ok;
    reg [D*W-1:0] history;
    reg [D-1:0] awake=0;
    wire [W-1:0] one={{(W-1){1'b0}},1'b1};
    wire at_press=phase==3 && button;
    wire [K-1:0] delay=TEST==4?0:(TEST==2 || TEST==3)?at_press:age;
    wire [W-1:0] mask=TEST==3 || TEST==4 || (TEST==5 && |age) || (TEST==2 && !at_press) ? 0 : one<<line;
    wire [W-1:0] old=history >> ((delay-1)*W);
    wire healthy=(delay==0 && mask==0);
    stamp_tx #(.K(K),.MODE(MODE)) tx(clk,main_ok,surface,sent);
    always @(posedge clk)begin
        awake<=(awake<<1)|main_ok;
        history<=(history<<W)|sent;
    end
    assign packet=(delay==0?sent:old)^mask;
    timed_reader #(.K(K),.MODE(MODE)) dut(.*);
    wire tell=TEST==0 || TEST==5;
    review #(.STYLE(1)) ref_gate(.seen(surface),.panel_ok(panel_ok && (!tell||healthy)),
        .helper(other),.draft_a(x),.draft_b(y),.draft(d2),.resident(r2),
        .ready(rd2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.confirm(a2),
        .update(u2),.effects(e2),.proposal(p2),.show(sh2),.event_out(o2),.stage(s2),.phase(f2),.*);
    wire equal_pins={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}==
                     {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2};
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);
    wire extra=(confirm && !a2) || (|proposal && proposal!=p2) ||
               (wr && (!w2 || update!=u2)) || (|effects && effects!=e2);
    wire bad_report=bound && (!(&awake) || sample_ok!=healthy);
    reg [2:0] wrong;
    wire crossed=confirm && surface!=proposal && |delay && ((TEST==3) || |mask);
    always @(posedge clk)
        if(!main_ok)wrong<=0;else wrong<={wrong[1:0],crossed};
    assign violation=tell ? (!equal_pins || !draft_ok || bad_report) :
                     TEST==1 ? extra :
                     TEST==4 ? effects[LANE] : wrong[2] && |effects && !e2;
endmodule
