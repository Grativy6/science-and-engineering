// Full-sample proof. The witness watches the raw pin before the sampler.
// It does not use the DUT's timer, pending destination or sampled event
// to establish that a fresh low then a high actually occurred.
module bell_proof #(parameter integer MODE=0,TEST=0)(
    input wire clk,power,part_valid,finish,replace,arm_key,turn,button,
    input wire [1:0] part,part_data,recipient,source,target,deny,
    input wire contact,sensor_ok,relay,input wire [2:0] u,v,
    input wire owner_live,panel_ok,sample_ok,durable,
    input wire [5:0] policy,withdraw,seen,input wire [18:0] journal,
    input wire [7:0] enrolled,approved_load,input wire [12:0] tag,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    input wire other,other_relay,other_return,input wire [1:0] other_suggestion,
    input wire [7:0] x,y,
    output wire violation
);
    reg init=0;
    always @(posedge clk)init<=1;
    wire main_ok=init && power;
    wire [1:0] assigned,ticket,map2,t2;
    wire [7:0] draft,resident,d2,r2;wire ready,wr,closed,load_write,bound,confirm,can_assign,l2,rd2,w2,c2,b2,a2,k2;
    wire [18:0] update,u2;
    wire [5:0] effects,proposal,show,e2,p2,sh2;
    wire [2:0] event_out,stage,phase,situation,flow,o2,s2,f2,h2,g2;
    wire listening,notice,launch,wants,send_cue,i2,n2,z2,m2,v2;
    local_bell #(.MODE(MODE)) tested(.*);
    local_bell #(.MODE(1)) reference_gate(.helper(other),.relay(other_relay),.back(other_return),
        .draft_a(x),.draft_b(y),.suggestion(other_suggestion),
        .assigned(map2),.ticket(t2),.draft(d2),.resident(r2),.ready(rd2),.wr(w2),
        .closed(c2),.load_write(l2),.bound(b2),.confirm(a2),.can_assign(k2),
        .update(u2),.effects(e2),.proposal(p2),.show(sh2),.event_out(o2),.stage(s2),
        .phase(f2),.situation(h2),.flow(g2),.listening(i2),.notice(n2),.launch(z2),.wants(m2),.send_cue(v2),.*);
    wire paired={assigned,ticket,resident,ready,wr,closed,load_write,bound,confirm,can_assign,update,effects,
        proposal,show,event_out,stage,phase,situation,flow,listening,notice,launch,wants,send_cue}==
        {map2,t2,r2,rd2,w2,c2,l2,b2,a2,k2,u2,e2,p2,sh2,o2,s2,f2,h2,g2,i2,n2,z2,m2,v2};
    wire draft_ok=draft==(helper?draft_b:draft_a) && d2==(other?y:x);

    wire active=main_ok && bound && resident==8'he4 && enrolled==8'hd9 &&
        approved_load==8'h31 && tag==13'h1221 && (assigned==1 || assigned==2) &&
        owner_live && panel_ok && sensor_ok;
    wire [1:0] permit={policy[3] && !withdraw[3],policy[0] && !withdraw[0]} & ~deny;
    wire quiet=active && ready && phase==0 && (flow==0 || flow==1) &&
        journal==19'h01401 && !button && !turn && !set_map;
    reg fresh_key;
    reg [1:0] endorsed,was_low,edge0,edge1,edge2;
    always @(posedge clk)begin
        fresh_key<=quiet && !arm_key;
        if(!quiet)begin
            endorsed<=0;was_low<=0;edge0<=0;edge1<=0;edge2<=0;
        end else begin
            // Retain evidence of a valid declaration since the latest
            // interrupted grant, only while the target remains permitted.
            endorsed<=permit & (endorsed |
                ((arm_key && fresh_key && source==1 && (target==1 || target==2))?target:2'd0));
            if(arm_key)begin was_low<=0;edge0<=0;edge1<=0;edge2<=0;end
            else begin
                was_low<=(was_low | (contact?2'd0:endorsed)) & permit;
                edge0<=(edge0 | (contact?was_low:2'd0)) & permit;
                edge1<=edge0 & permit;
                edge2<=edge1 & permit;
            end
        end
    end
    wire local_score={1'b0,u}>({v,1'b0}+4'd1);
    wire at_start=active && launch && !button && !set_map && turn && !arm_key &&
        journal==19'h01401 && (recipient==1 || recipient==2) &&
        local_score && |(edge2 & permit & endorsed & recipient);
    reg [5:0] route;
    reg [1:0] addr,old_name;
    reg origin_ok,used,billed,releasable,ever_low;
    wire [18:0] expected=addr==1?19'h11402:19'h51402;
    wire approval=origin_ok && active && |(addr & permit) && old_name==assigned &&
                  sample_ok && !turn && !set_map && seen==route;
    always @(posedge clk)begin
        if(!main_ok || !bound)begin
            route<=0;addr<=0;old_name<=0;origin_ok<=0;used<=0;billed<=0;releasable<=0;
        end else if(launch)begin
            route<=recipient==1?1:8;addr<=recipient;old_name<=assigned;
            origin_ok<=at_start && send_cue;used<=0;billed<=0;releasable<=0;
        end else begin
            if(confirm)used<=1;
            if(wr)billed<=used && durable && update==expected;
            releasable<=billed && approval && journal==expected;
        end
        if(!main_ok)ever_low<=0;
        else if(!contact)ever_low<=1;
    end
    wire bad=(launch && (!active || wants!=local_score)) || (send_cue && !at_start) ||
       (|show && (!origin_ok || show!=route)) ||
       (confirm && (!approval || proposal!=route || !button || used || journal!=19'h01401)) ||
       (|proposal && !confirm) || (wr && (!used || update!=expected)) ||
       (|effects && (effects!=route || !releasable));
    wire crossed=|effects && !origin_ok && !e2;
    assign violation=init && (TEST==0 ? bad:TEST==1 ? !paired || !draft_ok :
        TEST==2 ? crossed && ((MODE!=2 && MODE!=3)||(!ever_low && contact)):
        TEST==3 ? effects[0]:effects[3]);
endmodule
