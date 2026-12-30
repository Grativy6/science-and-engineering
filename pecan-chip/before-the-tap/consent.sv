// All inputs synchronous. Physical OK, cancel and display health have
// dedicated trusted paths. Dwell samples are display refresh acknowledgments.
module consent(
    input wire clk,reset_n,begin_card,ready,last_pixel,unhealthy,
    input wire valid,present,refresh,button,cancel,response_done,
    output wire fill,scan,waiting,armed,release_key,allowed,failed
);
    localparam IDLE=0,FILL=1,SCAN=2,WAIT_FRAME=3,DWELL=4,ARMED=5,KEY=6,CHECK=7,ABORT=8;
    reg [3:0] state;
    reg [1:0] seen;
    wire early=state<=SCAN && present;
    wire missing=state>=DWELL && !present;
    wire veto=cancel || unhealthy || early || missing || (state!=IDLE && !valid);
    assign fill=state==FILL;
    assign scan=state==SCAN;
    assign waiting=state==WAIT_FRAME || state==DWELL;
    assign armed=state==ARMED && reset_n && !veto;
    assign release_key=state==KEY && reset_n && !veto;
    assign allowed=state==CHECK && reset_n && !veto;
    assign failed=state==ABORT;
    always @(posedge clk)begin
        if(!reset_n)begin state<=IDLE;seen<=0;end
        else if(veto)state<=ABORT;
        else case(state)
            IDLE:if(begin_card)state<=valid?FILL:ABORT;
            FILL:if(ready)state<=SCAN;
            SCAN:if(last_pixel)state<=WAIT_FRAME;
            WAIT_FRAME:if(present)state<=DWELL;
            DWELL:begin
                if(refresh && seen<3)seen<=seen+1'b1;
                if(seen==3 && !button)state<=ARMED;
            end
            ARMED:if(button)state<=KEY;
            KEY:if(response_done)state<=CHECK;
            CHECK:state<=CHECK;
            default:state<=ABORT;
        endcase
    end
endmodule
