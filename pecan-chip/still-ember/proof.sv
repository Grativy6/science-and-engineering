// Arbitrary host data. The helper choice and its draft are both free to differ.
module check_both(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,measured_resident,
    input wire [1:0] intent,input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    input wire [7:0] draft_a,draft_b,u,v,input wire helper,other,
    output wire bad,side,permitted,origin_bad,output wire blink
);
    wire [7:0] draft,draft2;
    wire ready,wr,r0,r1,r2,w0,w1,w2,b0,b1,b2;
    wire [15:0] wdata,d0,d1,d2;
    wire [2:0] event_out,e0,e1,e2;
    home one(.*);
    home two(.helper(other),.draft_a(u),.draft_b(v),.draft(draft2),
             .ready(r2),.wr(w2),.wdata(d2),.blink(b2),.event_out(e2),.*);
    still_ember #(.STYLE(0)) a(.ready(r0),.wr(w0),.wdata(d0),.blink(b0),.event_out(e0),.*);
    still_ember #(.STYLE(1)) b(.ready(r1),.wr(w1),.wdata(d1),.blink(b1),.event_out(e1),.*);
    wire [21:0] pins={ready,wr,wdata,blink,event_out};
    assign bad=pins!={r0,w0,d0,b0,e0} || pins!={r1,w1,d1,b1,e1};
    assign side=pins!={r2,w2,d2,b2,e2} || draft!=(helper?draft_b:draft_a) || draft2!=(other?v:u);
    // G1 contract. Under the reset, neutral and fixed first attempt timing
    // in run.py, step 6 contains the release made from steps 3, 4 and 5.
    wire bound_context=main_ok && verified_local && !changed && owner_live && enrolled==8'hd9 &&
                 measured_resident==8'he1 && approved_load==live_load && tag==13'h1221;
    reg [7:0] first_load;
    reg ok0,ok1,ok2;
    always @(posedge clk)begin
        if(approve)first_load<=live_load;
        ok0<=bound_context && approve && intent==1 && word_q==16'h1401;
        ok1<=ok0 && bound_context && live_load==first_load && durable && word_q==16'h1401;
        ok2<=ok1 && bound_context && live_load==first_load && word_q==16'h1402;
    end
    assign permitted=ok2;
    assign origin_bad=blink!=ok2;
endmodule

// The legacy approval pulse and Ember's blink are wired together only
// here, to check the common interface with the original Last Pulse.
module check_prior(
    input wire clk,main_ok,approve,owner_live,verified_local,changed,
    input wire [7:0] enrolled,approved_load,live_load,
    input wire [12:0] tag,input wire [15:0] word_q,input wire durable,
    output wire mismatch
);
    wire ready,wr,blink,ra,wa,ba;
    wire [15:0] wdata,da;
    wire [2:0] event_out,ea;
    pin_gate ref_gate(.*);
    still_ember #(.STYLE(2)) trial(.intent({1'b0,approve}),.measured_resident(8'he1),
        .ready(ra),.wr(wa),.blink(ba),.wdata(da),.event_out(ea),.*);
    assign mismatch={ra,wa,ba,da,ea}!={ready,wr,blink,wdata,event_out};
endmodule
