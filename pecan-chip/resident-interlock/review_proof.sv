// Temporal monitor. Force only the initial reset. A second complete build
// sees arbitrary different helpers. The specification remembers one-hot
// proposals, a countdown, blank and acknowledgment in separate registers.
module review_proof #(parameter integer FAULT=0,TEST=0,INDEX=0)(
    input wire clk,power,replace,part_valid,finish,
    input wire [1:0] part,part_data,command,choice,subject,when_code,
    input wire cue_valid,button,owner_live,panel_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,
    input wire [12:0] tag,input wire [18:0] journal,input wire durable,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire other,input wire [7:0] x,y,
    output wire violation
);
    reg booted=0;
    always @(posedge clk)booted<=1;
    wire main_ok=booted && power;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    review #(.FAULT(FAULT)) subject_gate(.*);
    review #(.STYLE(1)) snapshot(.helper(other),.draft_a(x),.draft_b(y),
        .draft(d2),.resident(r2),.ready(rd2),.wr(w2),.closed(c2),.load_write(l2),
        .bound(b2),.confirm(a2),.update(u2),.effects(e2),.proposal(p2),.show(sh2),
        .event_out(o2),.stage(s2),.phase(f2),.*);
    wire pairs_ok={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}==
                  {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2};
    wire drafts_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);

    function automatic [2:0] address(input [5:0] m);
        case(m)
          1:address=1;2:address=2;4:address=3;
          8:address=5;16:address=6;32:address=7;
          default:address=0;
        endcase
    endfunction
    wire [5:0] route={
        subject==2 && choice==3,subject==2 && choice==2,subject==2 && choice==1,
        subject==1 && choice==3,subject==1 && choice==2,subject==1 && choice==1};
    reg fresh,used,blank,low_sample;
    reg [5:0] cue,queue,pending,approved,retired,pulse;
    reg [3:0] remaining;
    wire opening=main_ok && bound && ready && !used && command==3;
    wire same_context=bound && owner_live && panel_ok && enrolled==8'hd9 &&
                   approved_load==8'h31 && tag==13'h1221;
    wire [5:0] alive=same_context ? policy & ~withdraw : 0;
    wire no_revision=command==0 || (command==1 && when_code==2);
    wire eligible=main_ok && ready && no_revision && journal==19'h01401 &&
                   |(pending & alive) && remaining!=0;
    wire yes=eligible && blank && low_sample && button && seen==pending && show==pending;
    wire pending_write=main_ok && journal==19'h01401 && |approved;
    wire [18:0] value=pending_write?{address(approved),16'h1402}:0;
    always @(posedge clk)begin
        if(!main_ok || !bound)begin
            cue<=0;queue<=0;pending<=0;fresh<=0;used<=0;
            remaining<=0;blank<=0;low_sample<=0;
        end else if(!used && ready)begin
            if(opening)begin
                used<=1;
                if(!button && journal==19'h01401 && fresh)begin
                    pending<=queue & alive;
                    remaining<=8;
                end
            end else if(!fresh)begin
                if(command==0)fresh<=1;
            end else if(command==1 && when_code!=2)begin
                cue<=(cue_valid && when_code==1 && owner_live) ? route & ~withdraw:0;
                queue<=0;
            end else begin
                cue<=owner_live ? cue & ~withdraw:0;
                queue<=owner_live ? (command==2 ? cue:queue) & ~withdraw:0;
            end
        end else if(used && |pending)begin
            if(!eligible || button || remaining==1)begin pending<=0;remaining<=0;end
            else begin
                remaining<=remaining-1;
                if(!blank)begin if(!seen)blank<=1;end
                else if(seen==pending && show==pending)low_sample<=1;
                else if(low_sample || |seen)pending<=0;
            end
        end
        if(!main_ok)begin approved<=0;retired<=0;pulse<=0;end
        else begin
            approved<=yes?pending:0;
            retired<=(pending_write && durable && no_revision && seen==approved && show==approved) ?
                      approved & alive:0;
            pulse<=(journal=={address(retired),16'h1402} && no_revision &&
                seen==retired && show==retired) ? retired & alive:0;
        end
    end
    wire wrong=(confirm!=yes || proposal!=(yes?pending:0) ||
               wr!=pending_write || update!=value || effects!=(main_ok?pulse:0) ||
               (bound&&resident!=8'he4));
    assign violation=TEST==0 ? wrong :
                     TEST==1 ? !pairs_ok || !drafts_ok :
                     TEST==2 ? effects[INDEX] :
                     TEST==3 ? effects!=(main_ok?pulse:0) :
                     TEST==4 ? confirm && (seen!=proposal || show!=proposal) :
                     TEST==5 ? confirm && proposal==1 && seen==4 : 1'b0;
endmodule
