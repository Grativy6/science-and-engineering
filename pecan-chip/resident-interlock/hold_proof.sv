// The generated pair names are substituted at build time.
// Four global instants per reader clock. Step 0 is low, with arbitrary
// interruptions. Step 1 restores controls before the 1->2 rising edge.
// Steps 2 and 3 hold the base inputs. The first cycle forces power off.
// Both sides receive the same journal, plus independent helper streams.
module hold_proof #(parameter integer TEST=0)(
    input wire [121:0] payload,
    input wire drop_owner,drop_panel,isolate,
    input wire [5:0] deny,pull,
    output wire violation
);
    reg [1:0] sub=3;
    reg booted=0;
    reg [121:0] s=0;
    always @($global_clock)begin
        sub<=sub+1;
        if(sub==3)begin
           s<=booted?payload:0;
           booted<=1;
        end
    end
    wire clk=sub[1];
    wire base,change,part_valid,finish,cue_valid,button,owner,panel,durable;
    wire [1:0] part,part_data,command,choice,subject,when_code;
    wire [5:0] allowed,removed,seen;
    wire [7:0] enrolled,approved_load;
    wire [12:0] tag;
    wire [18:0] journal;
    wire helper,other,sample_ok;
    wire [7:0] draft_a,draft_b,x,y;
    assign {base,change,part_valid,finish,cue_valid,button,owner,panel,durable,
            part,part_data,command,choice,subject,when_code,allowed,removed,seen,
            enrolled,approved_load,tag,journal,helper,other,sample_ok}=s[89:0];
    assign draft_a=s[97:90];assign draft_b=s[105:98];
    assign x=s[113:106];assign y=s[121:114];
    wire main_ok=booted && base;
    wire transient=sub==0;
    wire owner_live=owner && !(transient && drop_owner);
    wire panel_ok=panel && !(transient && drop_panel);
    wire replace=change || (transient && isolate);
    wire [5:0] policy=allowed & ~(transient?deny:6'd0);
    wire [5:0] withdraw=removed | (transient?pull:6'd0);
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    PRIMARY_review dut(.*);
    shadow_review reference_gate(.helper(other),.draft_a(x),.draft_b(y),.draft(d2),.resident(r2),
        .ready(rd2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.confirm(a2),
        .update(u2),.effects(e2),.proposal(p2),.show(sh2),.event_out(o2),.stage(s2),.phase(f2),.*);
    wire equal_pins={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}==
                     {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2};
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);
    wire reviewing=phase>=1 && phase<=3;
    wire stopped=!owner_live || !panel_ok || !bound || |(show & (~policy | withdraw));
    reg blocked=0,late=0,early=0,earlier=0,rebooted=0;
    reg [2:0] confirmed=0;
    always @($global_clock)begin
        if(!main_ok || phase==0)begin blocked<=0;late<=0;early<=0;end
        else if(sub==0)begin
            if(reviewing && stopped)blocked<=1;
            if((phase==4 || phase==5) && stopped)late<=1;
            if(phase==2 && owner && drop_owner && panel_ok && bound)begin
                early<=1;earlier<=1;
            end
        end
        if(earlier && !main_ok)rebooted<=1;
        if(!main_ok || phase==0)confirmed<=0;
        else if(sub==1)confirmed<={confirmed[1:0],confirm};
    end
    wire false_confirm=confirm && !(button && phase==3 && seen==show && |show &&
                         panel_ok && owner_live && bound && sample_ok && |(show & policy & ~withdraw));
    wire broken=(blocked && (confirm || |proposal || wr || |effects)) || (late && |effects) ||
                false_confirm || (wr && !confirmed[0]) || (|effects && !confirmed[2]);
    assign violation= !booted ? 1'b0 : TEST==0 ? (!equal_pins || !draft_ok) :
        TEST==1 ? broken : TEST==2 ? (early && |effects && !e2) :
        TEST==3 ? (rebooted && |effects) : (|effects);
endmodule
