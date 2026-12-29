// One physical lamp module per instance. ID selects the fixed signing
// slot. No cable or host input can choose its name or its sensor word.
// The 128-bit challenge is reserved on the vote, before the output edge.
module lampname_origin #(parameter [1:0] ID=1, parameter W=128)(
    input wire clk,run,arm,release_req,driver,eye,
    input wire [1:0] target,input wire [W-1:0] challenge,
    output wire valid,output wire [W+8:0] statement
);
    reg reserved,closed;
    reg [W-1:0] turn;
    reg [1:0] name;
    always @(posedge clk or negedge run)begin
        if(!run)begin reserved<=0;closed<=0;turn<=0;name<=0;end
        else if(arm || release_req)begin
            if(arm && !reserved && !release_req && (target==1 || target==2) && |challenge)begin
                reserved<=1;turn<=challenge;name<=target;
            end else if(arm || !reserved || name!=target)closed<=1;
        end
    end
    wire ready;
    wire [5:0] result;
    // Every lamp has its own single, local driver and optical input.
    // Normalize them onto lane zero. A and B can report identical bits.
    gleam_sender original(.clk(clk),.run(run),.request(release_req),
        .returned_ack(1'b0),.reply_flip(1'b0),.driver({1'b0,driver}),
        .eye({1'b0,eye}),.word(result),.ready(ready));
    assign valid=ready && reserved && !closed;
    assign statement={turn,name,ID,result[4:0]};
endmodule

// The external checker verifies the complete same frame under both
// pinned keys and checks the domain and reader. 00 is no key, 11 is
// ambiguous. Data and signed_by must be one atomic verification result.
module lampname_check #(parameter W=128)(
    input wire clk,run,arm,release_req,cancel,offer,
    input wire [1:0] target,signed_by,source,for_lamp,
    input wire [W-1:0] challenge,returned_turn,
    input wire [4:0] observed,
    output wire accept,complete,confirmed,output reg [1:0] have,
    output reg [4:0] a,b,output wire open
);
    reg [1:0] named;
    reg [W-1:0] turn;
    reg reserved,started,closed;
    wire known=signed_by==1 || signed_by==2;
    assign complete=run && &have;
    assign open=run && reserved && started && !closed && !complete;
    assign accept=open && !arm && !cancel && !release_req && offer &&
        known && signed_by==source && !(|(have & signed_by)) &&
        for_lamp==named && returned_turn==turn;
    assign confirmed=complete && ((named==1 && a==9 && b==0) ||
                                   (named==2 && a==0 && b==9));
    always @(posedge clk or negedge run)begin
        if(!run)begin
            named<=0;turn<=0;reserved<=0;started<=0;closed<=0;
            have<=0;a<=0;b<=0;
        end else if(!complete && !closed)begin
            if(cancel)closed<=1;
            else if(arm)begin
                if(reserved || release_req || !(target==1 || target==2) || !challenge)closed<=1;
                else begin reserved<=1;named<=target;turn<=challenge;end
            end else if(release_req)begin
                if(!reserved || started || named!=target)closed<=1;
                else started<=1;
            end else if(accept)begin
                have<=have|signed_by;
                if(signed_by==1)a<=observed;else b<=observed;
            end
        end
    end
endmodule
