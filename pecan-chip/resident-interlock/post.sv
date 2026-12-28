// First-turn permission to review one fixed question. No word recognition.
// The owner key is physically separate from the ordinary action button.
// source 1 = local owner addressing this resident, 2 = another actor,
// 3 = a quotation, 0 = no declaration. Target and delete lines are one-hot.
// Notice is the local event. Reports from the helper have no standing.
// STYLE 0 shared phase, 1 independent per-person timers, 2 sampled stops.
// MODE 0 intended. 1 event alone. 2 borrowed declaration. 3 any addressee.
// 4 accept a held event. 5 catch up during generation. 6 any speaker.
// 7 accept a key held across binding. 8 helper report as the event.
module post_permission #(parameter integer STYLE=0,MODE=0)(
    input wire clk,connected,window,busy,launch,
    input wire [1:0] permits,recipient,
    input wire arm_key,notice,input wire [1:0] source,target,report,
    input wire reported_notice,
    output wire [1:0] ticket,output wire [2:0] situation
);
    localparam [1:0] RELEASED=0, NEED_LOW=1, NEED_RISE=2, DUE=3;
    wire ca=connected && permits[0],cb=connected && permits[1];
    wire borrowed=MODE==2 && !arm_key && report!=0;
    wire key=arm_key || borrowed;
    wire event_seen=notice || (MODE==8 && reported_notice);
    wire [1:0] destination=borrowed?report:target;
    wire acting=source==1 || MODE==6 || borrowed;
    wire valid=acting && (destination==1 || destination==2) && |(destination & permits);
    wire direct=MODE==1 && launch && notice && |(recipient & permits) &&
                (recipient==1 || recipient==2);
    wire [1:0] first=MODE==4?NEED_RISE:NEED_LOW;

    generate if(STYLE==1)begin: independent
        reg [1:0] a,b;
        reg released;
        wire free=a==0 && b==0;
        wire entry=window && !busy && !launch && free && released && arm_key && source==1;
        // Release readiness is stored independently in this reference.
        always @(posedge clk or negedge connected)
            if(!connected)released<=0;
            else released<=window && !busy && !launch && !arm_key && free;
        function automatic [1:0] advance(input [1:0] v,input chosen,input new_entry);
            if(launch)advance=(chosen && !arm_key && v==3)?3:0;
            else if(busy)advance=v==3?3:0;
            else if(!window)advance=0;
            else case(v)
                0:advance=new_entry?1:0;
                1:advance=!arm_key&&!notice?2:1;
                2:advance=arm_key?0:notice?3:2;
                default:advance=arm_key?0:3;
            endcase
        endfunction
        always @(posedge clk or negedge ca)
            if(!ca)a<=0;else a<=advance(a,recipient==1,entry && target==1);
        always @(posedge clk or negedge cb)
            if(!cb)b<=0;else b<=advance(b,recipient==2,entry && target==2);
        assign ticket={b==3,a==3};
        assign situation=a!=0 ? a+3'd1 : b!=0 ? b+3'd4 : {2'd0,released};
    end else begin: shared
        wire [1:0] who,progress;
        wire fresh;
        reg [1:0] dst,next_step;
        wire matching=who==recipient || MODE==3;
        wire do_event=window || (MODE==5 && (busy || launch));
        always @* begin
            dst=who;next_step=progress;
            if(direct)begin dst=recipient;next_step=DUE;end
            else if(!(|(who & permits)))begin
                dst=0;next_step=NEED_LOW;
                if(window && !busy && !launch)begin
                    if(!key)next_step=RELEASED;
                    else if((fresh || MODE==7) && valid)begin
                        dst=destination;next_step=first;
                    end
                end
            end else if(launch && (key || !matching || (progress!=DUE && MODE!=5)))begin
                dst=0;next_step=NEED_LOW;
            end else if((launch||busy) && MODE!=5)begin
                if(progress!=DUE)begin dst=0;next_step=NEED_LOW;end
            end else if(!do_event || (key && progress!=NEED_LOW))begin
                dst=0;next_step=NEED_LOW;
            end else if(progress==NEED_LOW && !key && !event_seen)next_step=NEED_RISE;
            else if(progress==NEED_RISE && event_seen)next_step=DUE;
        end
        if(STYLE==2)begin: sampled
            // Every word is occupied. A dip entirely between samples
            // leaves this version unchanged when the supply stays up.
            reg [2:0] code;
            always @(posedge clk or negedge connected)
                if(!connected)code<=0;
                else code<=dst==1 ? next_step+3'd1 : dst==2 ? next_step+3'd4 :
                           {2'd0,next_step==RELEASED};
            assign who=code<2 ? 0:code<5 ? 1:2;
            assign progress=who==0 ? (code==1 ? RELEASED:NEED_LOW) :
                            who==1 ? code-3'd1 : code-3'd4;
            assign fresh=code==1;
        end else begin: contact
            // Losing a live rail leaves nonzero phase bits. With no
            // destination these all mean cold. Only zero means released.
            reg ra,rb;reg [1:0] p;
            always @(posedge clk or negedge ca)if(!ca)ra<=0;else ra<=dst[0];
            always @(posedge clk or negedge cb)if(!cb)rb<=0;else rb<=dst[1];
            always @(posedge clk or negedge connected)
                if(!connected)p<=NEED_LOW;else p<=next_step;
            assign who={rb,ra};
            assign progress=p;
            assign fresh=p==RELEASED;
        end
        assign ticket=(progress==DUE && (who==1 || who==2))?who:0;
        assign situation=who==1 ? progress+3'd1 : who==2 ? progress+3'd4 : {2'd0,fresh};
    end endgenerate
endmodule
