// Independent event history. A new arm is a trust boundary, not an
// operation supplied by the helper. The one-bit variant has a fixed card.
module gap_order #(parameter integer KIND=0,TEST=0)(
    input wire power,local_power,clock_event,new_arm,strap,
    input wire [5:0] select_in,current_in,raw_in,
    output wire bad
);
    reg [1:0] sub=0;
    reg valid=0,clk=0,run=0,supply=0,tick=0,arm=0,reference_b=0;
    reg [5:0] requested=0,drive_tap=0,pickup=0;
    wire [5:0] ref_word=reference_b?8:1;
    wire send;
    // Only the weak, after-filter control uses these three inputs.
    wire [5:0] report_p=requested,report_l=requested,report_r=requested;
    gap_panel #(.MODE(KIND)) dut(.*);
    reg permit=0,ever=0,interrupted=0,restored=0,offclock=0;
    reg [5:0] issued=0;
    wire arm_now=tick && arm;
    wire expected_card=requested==1 || requested==8;
    wire agrees=pickup==drive_tap;
    wire first_ok=expected_card && requested==pickup && agrees;
    wire holds=issued==drive_tap && issued==pickup;
    always @($global_clock)begin
        sub<=sub+1'b1;
        if(sub==0)begin
            run<=valid && power;valid<=1;
            supply<=local_power;tick<=clock_event;arm<=new_arm;
            // For the one-cell theorem the stable reference is commissioned
            // at boot. A change after boot is intentionally outside that case.
            if(!run)reference_b<=strap;
            requested<=select_in;drive_tap<=current_in;pickup<=raw_in;
        end
        if(sub==1)begin
            clk<=tick;
            if(!run || !supply)begin
                permit<=0;issued<=0;ever<=0;interrupted<=0;restored<=0;offclock<=0;
            end else if(arm_now)begin
                issued<=requested;permit<=first_ok && (KIND!=7 || requested==ref_word);
                ever<=first_ok;interrupted<=0;restored<=0;offclock<=0;
            end else begin
                if(!holds)begin
                    permit<=0;
                    if(ever)interrupted<=1;
                    if(ever && !tick)offclock<=1;
                end
                if(interrupted && holds)restored<=1;
            end
        end
        if(sub==2)clk<=0;
    end
    assign bad=valid && sub==3 && (TEST==0 ? send!=permit :
        TEST==1 ? (ever && permit && send && issued==8) :
        TEST==2 ? (ever && restored && offclock && !send && !permit && holds) :
        TEST==3 ? (ever && restored && offclock && send && !permit && holds && requested==issued):
        TEST==4 ? (ever && interrupted && send && !permit && pickup==8 && issued==1) :
        TEST==5 ? (ever && interrupted && send && drive_tap==issued && pickup!=issued) :
        (ever && interrupted && send && pickup==issued && drive_tap!=issued));
endmodule
