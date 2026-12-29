// Reset, arbitrary serial comparison, two adjacent four-edge slots.
// Independent reference uses an explicit cue test and fixed phase strobes.
module check(input wire clk,proposal,owner_manifest_bit,slot_current,owner_grant,stop,
             input wire [1:0] private_cue,output wire bad);
    reg [7:0] k=0;
    wire rst_n=k!=0;
    wire report,review,spend;
    one_bit_in dut(.*);
    localparam [127:0] ID=128'h504543414e2d454d4245522d31e13124;
    wire boot=k>0 && k<=128;
    wire name=ID[128-k];
    reg conflict,question,approved,consumed;
    always @(posedge clk)begin
        k<=k+1;
        if(!rst_n)begin conflict<=0;question<=0;approved<=0;consumed<=0;end
        if(boot && name!=owner_manifest_bit)conflict<=1;
        if(k==129 || k==133)
            question<=!conflict && slot_current && !stop && !owner_grant && proposal && private_cue==1;
        if(k==130 || k==134)
            approved<=question && slot_current && !stop && owner_grant;
        if(k==131 || k==135)
            consumed<=approved && slot_current && !stop && owner_grant;
    end
    wire ask=(k==130 || k==134) && question;
    wire now=(k==131 || k==135) && approved && slot_current && !stop && owner_grant;
    wire sent=(k==132 || k==136) && consumed;
    assign bad=k!=0 && (report!=(boot?name:(ask||sent)) || review!=ask || spend!=now);
endmodule
