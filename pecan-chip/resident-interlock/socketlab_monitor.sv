// Only the verifier's atomic result and the committed enrollment arrive
// here. Restore is assumed to be supplied from the trusted checkpoint.
module socket_audit #(parameter integer TEST=0)(
 input wire clk,power,restore,owner_change,arm,release_req,cancel,offer,history_ok,at_issue,
 input wire [1:0] target,identity,source,for_lamp,
 input wire [127:0] challenge,returned_turn,input wire [4:0] observed,output wire bad
);
    reg init=0;always @(posedge clk)init<=1;
    wire run=power && init;
    wire past,live,change_now,accept,complete,confirmed,open,current;
    wire [1:0] have;
    wire [4:0] a,b;
    socket_reader original(.*);
    reg expected=0,retired=0,partial_cut=0;
    reg [1:0] saved;
    always @(posedge clk)begin
        if(!run)begin expected<=restore;retired<=0;partial_cut<=0;end
        else if(owner_change && !expected)begin
            expected<=1;retired<=1;saved<=have;
            partial_cut<=have==1 || have==2;
        end
    end
    wire from_b=identity==3 && source==2;
    wire past_key=from_b || (source==1 && identity==(at_issue?2:1));
    wire live_key=from_b || (source==1 && identity==(expected?2:1));
    wire should_move=owner_change && !expected;
    wire error=current!=expected || change_now!=should_move ||
        past!=(history_ok && past_key) || live!=(!should_move && live_key) ||
        (accept && (!live_key || should_move || cancel || !open || !offer)) ||
        (retired && (accept || have!=saved || open)) || (partial_cut && (complete || confirmed));
    assign bad=run && (TEST==0?error:
        TEST==1?partial_cut && current && have==2 && !complete:
        TEST==2?past && !live && current && !at_issue && identity==1:
        TEST==3?!past && history_ok && live && current && !at_issue && identity==2:
        TEST==4?confirmed && current && !retired:
        TEST==5?confirmed && !current:
        TEST==6?open && !accept && change_now && offer && have==2 && identity==1:
        1'b0);
endmodule
