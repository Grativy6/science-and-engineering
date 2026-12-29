// One observation slot per powered, reset-to-reset grant. Neither
// endpoint has a connection back to the decision, grant bank or driver.
module gleam_marks(
    input wire run,input wire [1:0] driver,eye,
    output reg [1:0] driven,seen,ended,repeat_seen
);
    genvar k;
    generate for(k=0;k<2;k=k+1)begin: pin
        always @(posedge driver[k] or negedge run)
            if(!run)driven[k]<=0; else driven[k]<=1;
        always @(posedge eye[k] or negedge run)
            if(!run)begin seen[k]<=0;repeat_seen[k]<=0;end
            else begin seen[k]<=1;repeat_seen[k]<=seen[k];end
        always @(negedge eye[k] or negedge run)
            if(!run)ended[k]<=0; else ended[k]<=seen[k];
    end endgenerate
endmodule

module gleam_sender(
    input wire clk,run,request,returned_ack,reply_flip,
    input wire [1:0] driver,eye,
    output wire [5:0] word,output wire ready
);
    wire [1:0] driven,seen,ended,repeat_seen;
    gleam_marks marks(.*);
    reg [2:0] step;
    reg dirty;
    reg [4:0] saved;
    // Zero means no observed crossing. 1 and 2 name completed flashes.
    // 3 both, 4 incomplete, 5 repeated, 6 early, 7 changing evidence.
    wire [2:0] code=dirty ? 6 : (|repeat_seen) ? 5 : (&seen) ? 3 :
        (|eye || seen!=ended) ? 4 : {1'b0,ended};
    wire [4:0] reading={driven,code};
    always @(posedge clk or negedge run)begin
        if(!run)begin step<=0;dirty<=0;saved<=0;end
        else case(step)
            0:if(request)begin
                dirty<=|seen || |eye || |driven || |driver;
                step<=1;
            end
            1:step<=2;
            2:begin saved<=reading;step<=3;end
            3:begin
                if(saved!=reading)saved<={driven,3'd7};
                step<=4;
            end
            4:if(returned_ack)step<=5;
            default:step<=5;
        endcase
    end
    assign ready=step==4;
    // A fixed level cannot satisfy both reads. The saved facts never change.
    wire [5:0] packet={~^saved,saved};
    assign word=reply_flip ? ~packet : packet;
endmodule

module gleam_reader(
    input wire clk,run,request,
    input wire [1:0] named,
    input wire incoming,input wire [5:0] payload,
    output reg got,mail_error,output reg [4:0] record,
    output wire flip,confirmed
);
    reg active,sampled;
    reg [1:0] target;
    wire legal=named==1 || named==2;
    always @(posedge clk or negedge run)begin
        if(!run)begin
            active<=0;sampled<=0;got<=0;mail_error<=0;target<=0;record<=0;
        end else if(!got && !mail_error)begin
            if(!active)begin
                if(incoming || (request && !legal))mail_error<=1;
                else if(request)begin active<=1;target<=named;end
            end else if(request || (sampled && !incoming))mail_error<=1;
            else if(incoming)begin
                if(!(^payload))mail_error<=1;
                else if(!sampled)begin sampled<=1;record<=payload[4:0];end
                else if(record!=~payload[4:0])mail_error<=1;
                else got<=1;
            end
        end
    end
    assign flip=sampled && !got && !mail_error;
    assign confirmed=got && !mail_error && (target==1 || target==2) &&
                     record[4:3]==target && record[2:0]=={1'b0,target};
endmodule
