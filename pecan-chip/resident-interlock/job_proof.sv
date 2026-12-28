// A reference with a four-value abstract map. It takes async actions on
// every global instant and changes the assignment only at real clock edges.
// No sampled clock shortcut for interruptions. The cable is absent.
module job_proof #(parameter integer MODE=0, TEST=0, LANE=0)(
    input wire [131:0] payload,
    input wire drop_owner,drop_panel,isolate,
    input wire [1:0] call_off,
    input wire [5:0] deny,pull,
    output wire violation
);
    reg [1:0] sub=3;
    reg booted=0;
    reg [131:0] s=0;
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
    wire set_map=s[122],back=s[123];
    wire [1:0] work=s[125:124],meal=s[127:126],suggestion=s[129:128];
    wire [1:0] cancel_name=s[131:130] | (transient?call_off:0);
    wire [1:0] assigned;wire can_assign;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,l2,rd2,w2,c2,b2,a2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,o2,s2,f2;
    job_gate #(.MODE(MODE)) dut(.*);

    localparam [1:0] COLD=0, MIP=1, TAV=2, WAITING=3;
    reg [1:0] memory=0;
    wire in_service=main_ok && b2 && owner_live && panel_ok;
    wire hit=memory==WAITING ? |cancel_name :
             (memory==MIP && cancel_name[0]) || (memory==TAV && cancel_name[1]);
    wire [1:0] current=(!in_service || hit)?COLD:memory;
    wire granted=current==MIP || current==TAV;
    wire quiet=rd2 && f2==0 && command==0 && !button;
    wire pairing=(work==MIP || work==TAV) && ((work^meal)==3);
    always @($global_clock)begin
        if(!in_service || hit)memory<=COLD;
        else if(sub==1 && !granted)begin
            if(!quiet || |cancel_name)memory<=COLD;
            else if(!set_map)memory<=WAITING;
            else if(current==WAITING && pairing)memory<=work;
            else memory<=COLD;
        end
    end
    hold_review reference_gate(.owner_live(owner_live&&granted),.command(granted?command:2'd0),
        .helper(other),.draft_a(x),.draft_b(y),.draft(d2),.resident(r2),
        .ready(rd2),.wr(w2),.closed(c2),.load_write(l2),.bound(b2),.confirm(a2),
        .update(u2),.effects(e2),.proposal(p2),.show(sh2),.event_out(o2),.stage(s2),.phase(f2),.*);
    wire equal_pins={ready,wr,closed,load_write,bound,confirm,update,effects,proposal,show,event_out,stage,phase,resident}==
                     {rd2,w2,c2,l2,b2,a2,u2,e2,p2,sh2,o2,s2,f2,r2};
    wire equal_map=assigned==(granted?current:2'd0) && can_assign==(current==WAITING);
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);

    // Independent provenance monitor. It never sees the hidden proposal
    // register. On cancellation discard the witness for its local cue.
    reg [5:0] origin=0,approved=0;
    reg [1:0] named=0;
    reg prepared=0,ever_set=0;
    wire [5:0] selected=(subject==1?6'd1:6'd8) << (choice-1'b1);
    wire usable=cue_valid && when_code==1 && (subject==1||subject==2) && choice!=0;
    always @($global_clock)begin
        if(sub==1 && set_map)ever_set<=1;
        if(!granted)begin origin<=0;prepared<=0;named<=0;end
        else if(sub==1 && ready && phase==0)begin
            if(command==1 && when_code!=2)begin
                origin<=usable?selected:0; named<=current;prepared<=0;
            end else if(command==2)prepared<=1;
        end
        if(!main_ok || !bound)approved<=0;
        else if(sub==1 && confirm)approved<=proposal;
        else if(phase==0)approved<=0;
    end
    wire no_origin=confirm && (!granted || !prepared || origin==0 || origin!=proposal ||
                              named!=assigned || !button || !sample_ok || seen!=origin);
    wire no_permit=sub==2 && |effects && (effects!=approved || !granted || assigned!=named);
    wire extra=(|effects && !e2 && ((MODE!=1 && MODE!=5) || !ever_set));
    assign violation=!booted?0:TEST==0 ? (!equal_map || !equal_pins || !draft_ok):
                  TEST==1 ? (no_origin || no_permit || assigned==3 || (|assigned && can_assign)):
                  TEST==2 ? (MODE==2 ? (|e2 && !effects) : extra):
                  effects[LANE];
endmodule
