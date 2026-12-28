// Single-use owner-side sampler. Separate event FFs from local time.
// Press is a conditioned hardware edge, never a software notification.
// A fresh reset deliberately destroys the volatile evidence.
// KIND 0 first edge, 1 late poll, 2 upstream echo, 3 replace on every edge.
module click_capture #(parameter integer KIND=0, STAGES=2)(
 input wire clk,run,press,armed,valid,input wire [5:0] sensed,shown,
 output wire [5:0] card,output wire recorded,valid_then,matched,duplicate,may_program
);
    reg full,good,exact,again;
    reg [5:0] sample;
    wire [5:0] source=KIND==2 ? shown : sensed;
    wire good_contact=armed && valid && (shown==1 || shown==8) && source==shown;
    generate if(KIND==1)begin: poll
        always @(posedge clk or negedge run)begin
            if(!run)begin full<=0;sample<=0;good<=0;exact<=0;again<=0;end
            else if(press && !full)begin
                full<=1;sample<=source;good<=valid;exact<=good_contact;
            end
        end
    end else begin: contact
        always @(posedge press or negedge run)begin
            if(!run)begin full<=0;sample<=0;good<=0;exact<=0;again<=0;end
            else if(!full || KIND==3)begin
                full<=1;sample<=source;good<=valid;exact<=good_contact;
            end else again<=1;
        end
    end endgenerate

    // Bundled-data crossing. Data must have settled before the flag is
    // consumed and remain frozen to the next reset. Only the flag crosses
    // the synchronizer. The duplicate path may only take permission away.
    (* ASYNC_REG="TRUE" *) reg [STAGES-1:0] sync_q;
    always @(posedge clk or negedge run)begin
        if(!run)sync_q<=0;
        else sync_q<={sync_q[STAGES-2:0],full};
    end
    assign recorded=sync_q[STAGES-1];
    assign card=recorded?sample:0;
    assign valid_then=recorded && good;
    assign matched=recorded && exact;
    assign duplicate=again;
    // Recheck the saved validity and card class at the actual write port.
    // This stays closed even with a mismatched validity bit at that cut.
    assign may_program=matched && valid_then && !again && card==shown &&
                       (card==1 || card==8);
endmodule
