// Private, single-use G1 write adapter. No recovery decoder input.
// All commands program one set-only cell. A pulse is consumed on the
// rising edge. A separate, subsequent completion may be arbitrarily late.
// Only stable, quiet, exact samples count. The raw bank owns retention.
module ink_store #(parameter integer W=5,FAULT=0)(
    input wire clk,run,sealing,request,input wire [18:0] update,
    input wire [W-1:0] reading,input wire readable,occupied,cmd_ready,ack,
    output wire [W-1:0] program_bit,output wire [18:0] journal,
    output wire seal_done,durable,open_seen,
    output wire [3:0] storage_stage,output wire [1:0] step,
    output wire target_b
);
    localparam [3:0] CHECK=0,RECHECK=1,FREE=2,ISSUE=3,WAIT_ACK=4,
                     READ1=5,READ2=6,DONE=7,LOCK=8;
    localparam [1:0] LAST=W==2 ? 0:W==3 ? 1:2;
    localparam [18:0] EMPTY=19'h01401, A=19'h11402, B=19'h51402;
    reg [3:0] state;
    reg [1:0] index;
    reg destination;
    wire quiet=readable && !occupied && !ack;
    wire blank=quiet && reading==0;
    assign open_seen=run && state==FREE && blank;
    assign storage_stage=state;
    assign target_b=destination;
    assign step=index;

    wire pending=state>=ISSUE && state<=READ2;
    wire [18:0] expected=destination?B:A;
    // A protected read transaction keeps the pre-write value exclusively
    // for the already-reserved seal. It cannot admit another candidate.
    wire reserved=run && sealing && pending;
    wire [W-1:0] full=W==2 ? (destination?2:1) :
                       W==3 ? (destination?5:3) : (destination?25:7);
    wire observed=run && state==DONE && quiet && reading==full;
    assign journal=open_seen || reserved ? EMPTY :
        (observed || (FAULT==1 && run && state==DONE)) ? expected:0;
    wire incoming=open_seen && sealing && request && (update==A || update==B);
    wire holding=reserved && request && update==expected;
    wire last=index==LAST;
    wire [W-1:0] first=W==2 ? (destination?2:1) :
                        W==3 ? (destination?4:2) : (destination?8:2);
    wire [W-1:0] prefix=index==0 ? 0 : index==1 ? first : first|(first<<1);
    wire [W-1:0] mask=index==0 ? first : last ? 1 : first<<1;
    wire [W-1:0] next=prefix|mask;
    wire allow_pulse=state==ISSUE && holding && quiet && cmd_ready && reading==prefix;
    // Fault 1 promises the result at submission and presents an internal
    // copy on final verification. Its physical write may still be lost.
    wire fast=FAULT==1 && incoming && cmd_ready;
    wire [W-1:0] first_fast=W==2 ? (update==B?2:1) : W==3 ? (update==B?4:2) : (update==B?8:2);
    assign program_bit=fast ? first_fast:allow_pulse ? mask:0;
    wire match_sample=holding && quiet && reading==next;
    wire bad_read=holding && quiet &&
        ((state==ISSUE && reading!=prefix) ||
         ((state==READ1 || state==READ2) && reading!=next));
    wire success=state==READ2 && match_sample && last;
    // Fault 2 drops both final comparison samples and trusts the completion.
    wire shortcut=FAULT==2 && state==WAIT_ACK && holding && ack && last;
    assign durable=success || fast || shortcut;
    assign seal_done=!sealing || durable || (pending && !holding) || bad_read ||
                     (!pending && !incoming);

    always @(posedge clk or negedge run)begin
        if(!run)begin state<=CHECK;index<=0;destination<=0;end
        else case(state)
          CHECK:if(quiet)state<=reading==0?RECHECK:LOCK;
          RECHECK:if(!quiet)state<=CHECK;else state<=reading==0?FREE:LOCK;
          FREE:begin
            if(!blank)state<=LOCK;
            else if(incoming)begin
                destination<=update==B;index<=0;
                state<=fast?DONE:ISSUE;
            end else if(sealing)state<=LOCK;
          end
          ISSUE:if(!holding || bad_read)state<=LOCK;
                else if(allow_pulse)state<=WAIT_ACK;
          WAIT_ACK:if(!holding)state<=LOCK;
                   else if(ack)state<=shortcut?DONE:READ1;
          READ1:if(!holding || bad_read)state<=LOCK;
                else if(match_sample)state<=READ2;
          READ2:if(!holding || bad_read)state<=LOCK;
                else if(!quiet)state<=READ1;
                else if(match_sample)begin
                    if(last)state<=DONE;
                    else begin index<=index+1'b1;state<=ISSUE;end
                end
          DONE:state<=LOCK;
          default:state<=LOCK;
        endcase
    end
endmodule
