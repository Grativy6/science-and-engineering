// Unrestricted tag bits, policy controls and retire line. A known
// refusal makes the existing slot invalid on Deliver. Responses can
// change independently at every later edge, including owner_grant.
module check(input wire clk,manifest,live,grant,stop,offer,
    input wire deny,input wire [1:0] cue,output wire bad);
    reg [7:0] k=0;
    reg held,late;
    wire reset_n=k!=0;
    wire deliver=k==131 || k==137;
    wire review_phase=k==132 || k==138;
    wire spend_phase=k==133 || k==139;
    wire report_phase=k==134 || k==140;
    wire current=live && !(deny && (deliver || spend_phase));
    always @(posedge clk)begin
        k<=k+1;
        if(!reset_n)begin held<=0;late<=0;end
        if(deliver)held<=deny;
        if(spend_phase)late<=deny;
    end
    wire report,running,op,cap,req,review,spend;
    retirement_gate dut(clk,reset_n,offer,report,running,op,cap,req,
        manifest,current,grant,stop,cue,review,spend);
    assign bad= reset_n && ((held && review_phase && (review || report)) ||
               ((held || deny) && spend_phase && spend) ||
               ((held || late) && report_phase && report));
endmodule
