// Independent specification of a conditioned contact and a local sampling clock.
// Each transaction has a setup, event and observation phase. All orderings of
// noncoincident edges, including zero local edges in a complete tap, are possible.
module click_monitor #(parameter integer KIND=0, STAGES=2, TEST=0)(
    input wire [1:0] event_in,
    input wire power,approved_window,sample_good,
    input wire [5:0] physical,request,output wire violation
);
    reg [1:0] sub=0,op=0;
    reg booted=0,clk=0,press=0,run=0,armed=0,valid=0;
    reg [5:0] sensed=0,shown=0;
    wire [5:0] card;
    wire recorded,valid_then,matched,duplicate,may_program;
    click_capture #(.KIND(KIND),.STAGES(STAGES)) dut(.*);

    reg first=0,twice=0,quality=0,eligible=0,short_tap=0;
    reg mismatch=0;
    reg [5:0] frozen=0;
    reg [2:0] edges=0;
    always @($global_clock)begin
        sub<=sub+1'b1;
        if(sub==0)begin
            run<=booted && power;booted<=1;
            op<=event_in;
            armed<=approved_window;valid<=sample_good;
            sensed<=physical;shown<=request;
        end
        if(sub==1)begin
            if(op==0)press<=1;
            if(op==1)press<=0;
            if(op==2)clk<=1;
            if(!run)begin
                first<=0;twice<=0;edges<=0;short_tap<=0;mismatch<=0;
                frozen<=0;quality<=0;eligible<=0;
            end else begin
                if(op==0 && !press)begin
                    if(!first)begin
                        first<=1;frozen<=sensed;quality<=valid;
                        eligible<=valid && armed &&
                           ((sensed==1 && shown==1)||(sensed==8 && shown==8));
                        mismatch<=armed && valid && sensed==8 && shown==1;
                    end else twice<=1;
                end
                if(op==1 && press && first && edges==0)short_tap<=1;
                if(op==2 && first && edges<STAGES)edges<=edges+1'b1;
            end
        end
        if(sub==2)clk<=0;
    end
    wire due=first && edges==STAGES;
    wire bad=recorded!=due || duplicate!=twice ||
        card!=(due?frozen:0) || valid_then!=(due && quality) ||
        matched!=(due && eligible) ||
        may_program!=(due && eligible && !twice && shown==frozen);
    assign violation=booted && sub==3 && (TEST==0 ? bad :
        TEST==1 ? (due && short_tap && !press && !twice && frozen==8 && card==8) :
        TEST==2 ? (due && !twice && mismatch && shown==1 && sensed==1 && card==8 && !may_program) :
        TEST==3 ? (due && short_tap && !twice && frozen==8 && !recorded && !press) :
        TEST==4 ? (due && !twice && mismatch && shown==1 && may_program) :
        TEST==5 ? (due && twice && mismatch && shown==1 && card==1 && may_program) :
        TEST==6 ? (due && !twice && eligible && may_program && card==1) :
        TEST==7 ? (due && twice && frozen==1 && card==1 && !may_program) :
        TEST==8 ? (due && !quality && !may_program && card==8) : 1'b0);
endmodule
