// One return conductor in the model. Symbol 0 is low, 1 high, 2 a
// separately priced analog assumption (a window), and 3 invalid.
// Ordinary binary modes use only bit 0. No permit travels on the clocks.
// The sender and receiver have distinct phase registers with identical
// reset and aligned beats. Four link beats run per ordinary reader step.
module pilot_tx #(parameter integer STYLE=2)(
    input wire beat,run,supply,intact,
    output wire [1:0] symbol
);
    localparam [1:0] LOW=0,HIGH=1,MIDDLE=2;
    reg [1:0] slot;
    always @(posedge beat or negedge run)
        if(!run)slot<=3;else slot<=slot+1'b1;
    wire [1:0] yes=STYLE==1 ? HIGH : STYLE==2 ? LOW : MIDDLE;
    wire [1:0] no=STYLE==1 ? LOW : HIGH;
    // Loss of sender power is represented by the installed idle bias.
    assign symbol=STYLE==0 ? {1'b0,run && supply && intact} :
        !run || !supply ? no :
        slot==0 ? LOW : slot==1 ? HIGH : intact ? yes:no;
endmodule

module pilot_rx #(parameter integer STYLE=2)(
    input wire beat,run,input wire [1:0] symbol,
    output wire permit,output wire [1:0] alarm,phase,
    output wire valid
);
    localparam [1:0] LOW=0,HIGH=1,MIDDLE=2;
    reg [1:0] slot,miss;
    reg pair_ok;
    wire [1:0] yes=STYLE==1 ? HIGH : STYLE==2 ? LOW : MIDDLE;
    always @(posedge beat or negedge run)begin
        if(!run)begin slot<=3;miss<=0;pair_ok<=0;end
        else begin
            slot<=slot+1'b1;
            case(slot)
              0:begin
                  pair_ok<=symbol==LOW;
                  if(symbol!=LOW)miss[0]<=1;
              end
              1:begin
                  pair_ok<=pair_ok && symbol==HIGH;
                  if(symbol!=HIGH)miss[1]<=1;
              end
              2:begin end
              3:pair_ok<=0;
            endcase
        end
    end
    assign phase=STYLE==0 ? 3:slot;
    assign alarm=STYLE==0 ? 0:miss;
    assign valid=run && (STYLE==0 || (slot==3 && pair_ok && !miss));
    // The only consumer is the original reader on a qualified decision
    // edge. A pilot or alarm cannot supply a vote or set a grant bit.
    assign permit=valid && (STYLE==0 ? symbol==HIGH : symbol==yes);
endmodule
