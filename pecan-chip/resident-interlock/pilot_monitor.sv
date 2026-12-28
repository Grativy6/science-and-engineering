// Clock-level specification for the coded modes. One step per link beat.
// Incoming values are arbitrary. A second, ideal path checks that aligned
// powered hardware actually transports every permit and every refusal.
module pilot_monitor #(parameter integer STYLE=2,TEST=0)(
    input wire beat,power,intact,input wire [1:0] value,
    output wire bad
);
    reg init=0;
    always @(posedge beat)init<=1;
    wire run=init && power;
    wire [1:0] symbol=STYLE==3?value:{1'b0,value[0]};
    wire [1:0] phase,alarm;
    wire valid,permit;
    pilot_rx #(.STYLE(STYLE)) dut(.*);
    wire [1:0] tx,p2,fault2;
    wire delivered,ok;
    pilot_tx #(.STYLE(STYLE)) tx0(beat,run,1'b1,intact,tx);
    pilot_rx #(.STYLE(STYLE)) rx0(beat,run,tx,delivered,fault2,p2,ok);
    // Independent one-hot timeline and retained samples.
    reg [3:0] where=8;
    reg had_low=0,had_high=0,started=0;
    reg [1:0] faults=0;
    reg [3:0] highs=0,lows=0;
    always @(posedge beat)begin
        if(!run)begin
            where<=8;started<=0;had_low<=0;had_high<=0;
            faults<=0;highs<=0;lows<=0;
        end else begin
            where<={where[2:0],where[3]};
            if(where[3])begin had_low<=0;had_high<=0;started<=1;end
            if(where[0])begin
                had_low<=symbol==0;
                if(symbol!=0)faults[0]<=1;
            end
            if(where[1])begin
                had_high<=symbol==1;
                if(symbol!=1)faults[1]<=1;
            end
            highs<={highs[2:0],symbol==1};
            lows<={lows[2:0],symbol==0};
        end
    end
    wire decision=started && where[3];
    wire clear=decision && had_low && had_high && !faults;
    wire correct=STYLE==1 ? symbol==1 : STYLE==2 ? symbol==0 : symbol==2;
    wire wrong=valid!=clear || permit!=(clear && correct) || alarm!=faults ||
        !where[phase] || (|faults && permit) ||
        (&highs && !alarm[0]) || (&lows && !alarm[1]) ||
        |fault2 || !where[p2] || ok!=decision || delivered!=(decision && intact);
    assign bad=run && (TEST==0?wrong:
        TEST==1?permit && delivered:
        TEST==2?(&highs && alarm[0] && !permit):
        TEST==3?clear && !intact && permit && symbol==1:
        TEST==4?clear && !intact && permit && symbol==0:
        TEST==5?clear && !intact && permit && symbol==2:
        TEST==6?decision && !permit && !alarm && symbol==1:
        1'b0);
endmodule
