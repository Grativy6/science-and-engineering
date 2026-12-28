// Same clock as the original reader. Two qualifying edges delimit one
// complete period. A disqualifying event can clear a history at any time.
// 0 protected, 1 bypass, 2 before only, 3 polled, 4 held-level control,
// 5 count one edge, 6 watch the command, 7 stop monitoring after vote.
module settle_guard #(parameter integer KIND=0)(
 input wire clk,run,step,press,armed,again,
 input wire [5:0] request,primary,optical_l,optical_r,
 input wire valid,distinct,
 output wire settled,at_press,pending,deliver,agree
);
    // Only the observed words and independent stops reach the fast clear.
    // A combinational display command may glitch across a state change.
    // Compare it at the sampling edges and the qualified contact instead.
    wire watch=run && valid && distinct;
    wire sense_a=watch && primary==1 && optical_l==1 && optical_r==1;
    wire sense_b=watch && primary==8 && optical_l==8 && optical_r==8;
    assign agree=(sense_a && request==1) || (sense_b && request==8);
    wire a_ok=KIND==6 ? run : sense_a;
    wire b_ok=KIND==6 ? run : sense_b;
    wire [1:0] next_a,next_b;
    reg [1:0] a,b;
    assign next_a={a[0],request==1};
    assign next_b={b[0],request==8};
    generate if(KIND==3)begin: polled
        always @(posedge clk or negedge run)
            if(!run)begin a<=0;b<=0;end else begin
                a<=a_ok ? next_a : 2'b0;
                b<=b_ok ? next_b : 2'b0;
            end
    end else begin: tracked
        always @(posedge clk or negedge a_ok)
            if(!a_ok)a<=0;else a<=next_a;
        always @(posedge clk or negedge b_ok)
            if(!b_ok)b<=0;else b<=next_b;
    end endgenerate
    wire a_ready=KIND==5 ? a[0] : &a;
    wire b_ready=KIND==5 ? b[0] : &b;
    assign settled=run && (a_ready || b_ready);
    wire same_card=(a_ready && request==1) || (b_ready && request==8);
    // An early high never turns into a fresh contact. The first-edge
    // recorder outside this block detects another press before reset.
    reg timely;
    always @(posedge press or negedge settled)
        if(!settled)timely<=0;
        else timely<=armed && same_card;
    assign at_press=timely && !again;
    wire live=armed && settled && same_card && !again && (KIND==4 || timely);
    reg sampled;
    always @(posedge clk or negedge run)
        if(!run)sampled<=0;
        else sampled<=live && step && press;
    assign pending=sampled && live;
    // A sampled high may be released before the following local edge.
    // There is no new proposal if either reader edge is unavailable.
    assign deliver=KIND==1 ? press : step && live && (KIND==2 ? press : sampled);
endmodule
