// Bit order is {A, B}. 01 is STOP, 10 may continue the local checks.
// STYLE 0 is the candidate. STYLE 1 deliberately pays attention to the
// new mismatch one edge too late. STYLE 2 omits the test symbols.
module rails_tx #(parameter integer STYLE=0)(
    input wire beat,run,supply,intact, output wire [1:0] symbol
);
    reg [1:0] slot;
    always @(posedge beat or negedge run)
        if (!run) slot<=3; else slot<=slot+1'b1;
    wire a=run && supply && (STYLE==2 ? intact :
                            slot==0 ? 1'b0 : slot==1 ? 1'b1 : intact);
    assign symbol={a,~a};
endmodule

module rails_rx #(parameter integer STYLE=0)(
    input wire beat,run,input wire [1:0] symbol,
    output wire permit,output wire [2:0] alarm,output wire [1:0] phase,output wire valid
);
    reg [1:0] slot,miss;
    reg primed,blocked;
    wire testing=STYLE!=2 && !slot[1];
    wire sample=STYLE==2 || (slot==3 && primed);
    wire [1:0] expected=slot==0 ? 2'b01 : 2'b10;
    wire [1:0] wrong=testing ? symbol ^ expected : 2'b00;
    wire equal=symbol[1]==symbol[0];
    always @(posedge beat or negedge run)begin
        if(!run)begin
            slot<=3;
            primed<=0;
            blocked<=0;
            miss<=0;
        end else begin
            slot<=slot+1'b1;
            if(slot==1)primed<=1;
            if((|wrong) || (sample && equal))blocked<=1;
            miss<=miss | wrong;
        end
    end
    assign alarm={blocked,miss};
    assign phase=STYLE==2 ? 2'd3 : slot;
    assign valid=run && sample && !blocked;
    // Explicit current-value comparison. Reading blocked alone here
    // would see the old register on the very edge that sets the alarm.
    assign permit=valid && (STYLE==1 ? symbol[1] : symbol==2'b10);
endmodule
