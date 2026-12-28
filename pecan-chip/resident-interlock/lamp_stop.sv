// A post-decision clamp. The independent clock has no path to the
// request, the approval or the nonvolatile writer. It can only mask
// a level the original reader is already driving.
// 0 reuse the existing addressed ticket. 1 separate qualifying latches.
// Controls: 2 sample the veto only on the reader edge, 3 combinational
// owner restore, 4 observer restart, 5 one-reader-cycle capture pulse.
module lamp_stop #(parameter integer MODE=0,R=4,EXTRA=0)(
    input wire clk,ref_clk,run,ref_ok,confirm,
    input wire [5:0] raw,proposal,input wire [1:0] ticket,
    input wire live_a,live_b,owner_live,
    output wire [5:0] visible,output wire window_live,captured,expired
);
    // A reference reset must take down the lamp path *itself*. Restart
    // can reset the counter, but cannot set this reader-side latch.
    wire clear_ref=run && ref_ok;
    reg armed;
    wire arm_ok=MODE==4 ? run : clear_ref && !expired;
    always @(posedge clk or negedge arm_ok)
        if(!arm_ok)armed<=0;
        else if(confirm)armed<=1;

    reg sample_pulse;
    always @(posedge clk or negedge run)
        if(!run)sample_pulse<=0;else sample_pulse<=confirm;
    wire to_ref=MODE==5 ? sample_pulse:armed;
    (* ASYNC_REG="TRUE" *) reg first_q,second_q,extra_q;
    reg [R-1:0] elapsed;
    assign expired=elapsed[R-1];
    assign captured=EXTRA ? extra_q:second_q;
    always @(posedge ref_clk or negedge clear_ref)begin
        if(!clear_ref)begin
            first_q<=0;second_q<=0;extra_q<=0;elapsed<=0;
        end else begin
            first_q<=to_ref;second_q<=first_q;extra_q<=second_q;
            if(captured && !expired)elapsed<=elapsed+1'b1;
        end
    end
    wire pass=armed && clear_ref && !expired;
    assign window_live=pass;

    generate if(MODE==1)begin: parallel
        // Shadow the independent physical stop contacts from the vote.
        reg a,b;
        always @(posedge clk or negedge live_a)
            if(!live_a)a<=0;else if(confirm)a<=proposal[0];
        always @(posedge clk or negedge live_b)
            if(!live_b)b<=0;else if(confirm)b<=proposal[3];
        assign visible=raw & {2'b0,pass&&b,2'b0,pass&&a};
    end else if(MODE==2)begin: edge_only
        reg emitted;
        always @(posedge clk or negedge run)
            if(!run)emitted<=0;else emitted<=pass;
        assign visible=emitted?raw:0;
    end else if(MODE==3)begin: returns
        assign visible=(pass && owner_live)?raw:0;
    end else begin: reuse
        assign visible=raw & {2'b0,pass&&ticket[1],2'b0,pass&&ticket[0]};
    end endgenerate
endmodule
