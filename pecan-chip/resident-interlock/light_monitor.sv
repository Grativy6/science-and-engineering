// Interleaving monitor. Stable inputs settle before the selected event.
// Code 0 asserts the button, 1 releases it, 2 pulses the reader, 3 waits.
module light_monitor #(parameter integer TEST=0)(
 input wire power,allow,input wire [1:0] which,route_group,
 input wire [5:0] demand,primary,left,right,
 input wire [2:0] healthy,output wire bad
);
    reg [1:0] sub=0,op=0,groups=0;
    reg boot=0,clk=0,press=0,run=0,armed=0;
    reg [5:0] sensed=0,optic_l=0,optic_r=0,shown=0;
    reg [2:0] valid=0;
    wire recorded,known,unanimous,matched,duplicate,may_program,separate;
    wire [5:0] card;
    wire [17:0] reports;
    wire [2:0] quality;
    light_capture gate(.*);
    reg first=0,more=0,apart=0,eligible=0,fleeting=0;
    reg [1:0] ticks=0;
    reg [17:0] saved=0;
    reg [2:0] status=0;
    reg [5:0] target=0;
    always @($global_clock)begin
        sub<=sub+1'b1;
        if(sub==0)begin
            run<=power && boot;boot<=1;
            op<=which;groups<=route_group;shown<=demand;
            armed<=allow;valid<=healthy;
            sensed<=primary;optic_l<=left;optic_r<=right;
        end
        if(sub==1)begin
            if(op==0)press<=1;
            if(op==1)press<=0;
            if(op==2)clk<=1;
            if(!run)begin
                first<=0;more<=0;apart<=0;ticks<=0;eligible<=0;fleeting<=0;
                saved<=0;status<=0;target<=0;
            end else begin
                if(!press && op==0)begin
                    if(first)more<=1;
                    else begin
                        first<=1;saved<={optic_r,optic_l,sensed};status<=valid;
                        apart<=groups==1 || groups==2;target<=shown;eligible<=armed;
                    end
                end
                if(press && op==1 && first && ticks==0)fleeting<=1;
                if(op==2 && first && ticks<2)ticks<=ticks+1'b1;
            end
        end
        if(sub==2)clk<=0;
    end
    wire due=ticks==2;
    wire eligible_now=due && eligible && !more && apart && &status &&
        (target==1 || target==8) && saved=={3{target}} && shown==target;
    wire violation=recorded!=due || duplicate!=more || may_program!=eligible_now ||
        quality!=(due?status:0) || reports!=(due?saved:0) || separate!=(due && apart);
    assign bad=boot && sub==3 && (TEST==0?violation:
        TEST==1? (due && fleeting && saved=={6'd8,6'd8,6'd1} && known && card==8 && !may_program):
        TEST==2? (due && more && unanimous && target==1 && !may_program):
        TEST==3? (may_program && card==8 && !fleeting && press):
        TEST==4? (due && apart && known && card==0 && &status && !matched):0);
endmodule
