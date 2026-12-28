// Isolated experiment. One empty receipt cell at 0x0042 per provisioned turn.
// A one-way decision tap is sampled at the same modeled edge as the gate.
// The local 2 MHz test clock continues while Vhold is in range. No retry.
module witness_spi(
    input wire clk,hold_ok,input wire [2:0] event_in,
    output reg cs_n,sck,mosi,output wire done
);
    reg [6:0] step;
    reg [2:0] cause;
    wire [7:0] mark={1'b0,cause,1'b0,cause};
    wire [31:0] frame={8'h02,16'h0042,mark};
    wire [7:0] enable_write=8'h06;
    wire known=event_in==1 || event_in==2 || event_in==4;
    assign done=hold_ok && step==86;
    always @(posedge clk or negedge hold_ok)begin
        if(!hold_ok)begin
            step<=0;cause<=0;cs_n<=1;sck<=0;mosi<=0;
        end else if(step==0)begin
            if(known)begin cause<=event_in;step<=1;end
        end else if(step<86)begin
            step<=step+1'b1;
            if(step>=1 && step<=17)begin
                cs_n<=0;sck<=!step[0];
                if(step[0] && step<17)mosi<=enable_write[7-step[3:1]];
            end else if(step>=20 && step<=84)begin
                cs_n<=0;sck<=step[0];
                if(!step[0] && step<84)mosi<=frame[31-((step-20)>>1)];
            end else begin cs_n<=1;sck<=0;mosi<=0;end
        end
    end
endmodule
