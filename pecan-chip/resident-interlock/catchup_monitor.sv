// One proof step per link opportunity. Phase 3 enables the reader clock.
// FAMILY 0 treats the level and high-probe enable as arbitrary.
// FAMILY 1 runs an aligned receiver and a stop latched at the panel.
module catchup_monitor #(parameter integer STYLE=0,FAMILY=0,TEST=0)(
    input wire beat,power,step,verify,eligible,observed,probe,
    input wire stop,substitute,choose_a,level,input wire [1:0] travel,
    output wire bad
);
    reg init=0;
    always @(posedge beat)init<=1;
    wire run=init && power;
    reg [1:0] phase=3;
    reg stop_held=0;
    wire boundary=phase==3;
    always @(posedge beat)begin
        if(!run)begin phase<=3;stop_held<=0;end
        else begin
            phase<=phase+1'b1;
            if(stop)stop_held<=1;
        end
    end
    // Complete delivery by the beat following the withdrawal. On the
    // withdrawal beat either pin may still be carrying old data.
    wire [1:0] data=stop_held ? 2'b01 : stop ? (2'b10 ^ travel) : 2'b10;
    wire [1:0] ideal=phase==0 ? 2'b01 : phase==1 ? 2'b10 : data;
    wire [1:0] pins=!substitute ? ideal :
                    choose_a ? {level,ideal[0]} : {ideal[1],level};
    wire [1:0] actual;
    wire [2:0] diagnosis;
    wire received,frame;
    rails_rx rx(beat,run,pins,received,diagnosis,actual,frame);
    wire live=FAMILY ? received : observed;
    wire [1:0] scan_phase=FAMILY ? actual : (probe ? phase : 2'd2);
    wire advance,qualified,waiting,kept,fresh;
    catchup_ce #(.STYLE(STYLE)) dut(.clk(beat),.rx_beat(beat),.reader_step(step),.*);

    reg previous=0,ready=0,progress=0;
    always @(posedge beat)begin
        if(!run)begin previous<=0;ready<=0;progress<=0;end
        else if(boundary)begin
            previous<=verify;
            ready<=verify && !previous && eligible && step && live;
            progress<=0;
        end else if(phase==1 && (FAMILY || probe))progress<=1;
    end
    wire accept=verify && step && advance && qualified && eligible;
    wire reference=verify && previous && ready && progress && step && live && eligible;
    wire mismatch=accept!=reference || (verify && !previous && advance) ||
                  (verify && previous && fresh!=progress);
    wire exposure=(actual!=phase) || (accept && (stop_held || !received || pins!=2 || !frame || |diagnosis));
    assign bad=run && boundary && (
        TEST==0 ? (FAMILY ? exposure : mismatch) :
        TEST==1 ? accept && !stop_held && !stop :
        TEST==2 ? accept && stop_held && !live :
        TEST==3 ? accept && !progress :
        TEST==4 ? accept && !stop_held && stop && substitute && travel==1 && pins==2 :
        TEST==5 ? previous && ready && !accept && stop_held && pins==1 :
        TEST==6 ? previous && ready && !progress && live && verify && step && eligible && !accept :
        1'b0);
endmodule
