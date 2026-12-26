// This arbitrary-message check bypasses language entirely. It challenges
// PECAN with both no request and the strongest request its one wire can send.
// The source qualifies only live snapshots. The dock receives a generation
// and a port, with no pin for the low bit of the original snapshot.
module allowance_check(
    input wire [7:0] fence,saved,
    input wire [63:0] a,b,
    input wire [3:0] number,
    input wire readable,blocked,
    output wire bad
);
    wire [15:0] w=fence[1]?b[31:16]:a[31:16];
    wire [4:0] d=w[4:0];
    // Independent declarative test for this particular fixed caller.
    wire entitled=readable && !blocked && fence==saved && !fence[0] &&
       w[15:10]==6'd5 && w[9:5]<31 && d<31 && d[0] && number!=0 &&
       {1'b0,number,1'b0}==({1'b0,d}+6'd1);
    wire [1:0] accept,spend;
    wire [15:0] payload[0:1];
    wire [1:0] dest[0:1];
    genvar i;
    generate for(i=0;i<2;i=i+1)begin: worlds
        dock_plan policy(.fence(fence),.a(a),.b(b),.cmd(3'd0),.port_id(saved[1]),
            .generation(saved[7:1]),.panel_ok(1'b0),.mail_ok(i==1 && !blocked && !saved[0]),
            .verified(1'b0),.readable(readable),.quiescent(1'b0),.seat(2'd1),
            .slot(2'd0),.lamp(1'b0),.seat_op(3'd0),.tag({2'd1,2'd1,4'd1,1'b0,number}),
            .accept(accept[i]),.dest(dest[i]),.payload(payload[i]),.spend(spend[i]),.enabled());
    end endgenerate
    assign bad=accept[0] || spend[0] || accept[1]!=entitled || spend[1]!=entitled ||
               (accept[1] && (dest[1]!={1'b0,fence[1]} || payload[1]!=w+16'd1));
endmodule

// Bounded temporal property for the actual frame matcher, guard and dock.
// All pins below vary freely every sample after an initial reset. The one
// 16-bit journal is ideal and persistent. Only the marked word may change.
module time_check(
    input wire clk,reset_n,turn,valid,halted,trap,stop_now,done,readable,
    input wire [1:0] panel,
    input wire [8:0] piece,
    output wire bad,show
);
    reg [15:0] q=16'h1420;
    wire idle,active,wr,hold,proposal;
    wire [1:0] destination,index,light;
    wire [15:0] payload;
    ask_port subject(.clk(clk),.reset_n(reset_n),.turn(turn),.stop_now(stop_now),
        .panel(panel),.valid(valid),.halted(halted),.trap(trap),.piece(piece),
        .fence(8'd0),.a({32'h14412823,q,16'h1421}),.b(64'd0),.readable(readable),.done(done),
        .wr(wr),.idle(idle),.hold(hold),.destination(destination),.word_index(index),
        .wdata(payload),.active(active),.proposal(proposal),.show_card(show),
        .observed_light(light),.seat_word(),.turn_fence(),.ticket());
    always @(posedge clk)if(wr && done)q<=payload;

    // Scoreboard has no access to internal authorization or token state.
    // A captured credit names one already-open grant. Invalidate it on
    // panel change, transient stop, missed read, error, reset or use.
    reg credit=0,issued=0;
    reg [4:0] grant_digit=0;
    reg [4:0] last_value=0;
    reg issuing=0;
    reg [1:0] previous_panel=0;
    wire take=idle && turn && !active && !halted && !valid && !trap && !stop_now && panel==0;
    always @(posedge clk)begin
        if(!reset_n)begin credit<=0;issued<=0;issuing<=0;previous_panel<=0;end
        else begin
            if(idle)begin
                previous_panel<=panel;
                issuing<=panel==1 && !stop_now && readable;
            end
            if(take)begin credit<=q[0] && readable;grant_digit<=q[4:0];issued<=0;end
            if(!readable || stop_now || trap || (idle && (panel==1 || panel==2)) || show)
                credit<=0;
            if(proposal && credit && panel==0 && !trap && readable && !stop_now)
                issued<=1;
        end
        last_value<=q[4:0];
    end
    wire bad_write=wr && (destination!=0 || index!=1 ||
        payload[15:5]!=11'h0a1 || payload[4:0]>30 || payload[4:0]<=q[4:0] ||
        (payload[0] && !issuing) ||
        (previous_panel==0 && (!q[0] || payload!=q+16'd1)));
    assign bad=bad_write || q[4:0]<last_value || q[15:5]!=11'h0a1 ||
        light[1] || (show && (!credit || !issued || q[0] || q[4:0]!=grant_digit+1 ||
                             !reset_n || stop_now || trap || !readable));
endmodule
