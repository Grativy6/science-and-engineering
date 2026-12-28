// Absolute-time monitor. Capture the press, then count all sampled edges
// regardless of the storage controller's state or progress indications.
    reg counting=0,expired=0;
    reg [5:0] age=0;
    always @(posedge clk)begin
        if(!run || !bound || launch)begin counting<=0;expired<=0;age<=0;end
        else if(confirm)begin counting<=1;expired<=0;age<=0;end
        else if(counting)begin
            if(age<63)age<=age+1'b1;
            if(expiry)expired<=1;
        end
    end
    wire outside=|effects && (!counting || age>25 || age<18 || expired);
    wire hanging=phase==4 && (!counting || age>=24);
    wire overrun=outside || hanging || (expiry && (durable || |program_bit)) ||
                 (expired && (durable || |program_bit));
    // Compare the actual bus, the owner controls, helper selection and
    // controller state. The age encodings and internal penalties may differ.
    wire [6:0] p2;
    wire [1:0] names2,t2,step2;
    wire [7:0] d2,r2;
    wire [5:0] e2,prop2,sh2;
    wire [2:0] ev2,sg2,ph2,si2,fl2;
    wire cl2,re2,write2,ld2,b2,y2,ln2,want2,cue2,n2,l2,can2;
    wire [18:0] upd2,j2;
    wire sd2,du2,o2,tb2,x2;
    wire [3:0] ss2;
    timed_ink #(.STYLE(1)) reference_timer(
        .expiry(x2),.credit(),.cost(),.program_bit(p2),.assigned(names2),
        .ticket(t2),.step(step2),.draft(d2),.resident(r2),.effects(e2),
        .proposal(prop2),.show(sh2),.event_out(ev2),.stage(sg2),.phase(ph2),
        .situation(si2),.flow(fl2),.closed(cl2),.ready(re2),.wr(write2),
        .load_write(ld2),.bound(b2),.confirm(y2),.launch(ln2),.wants(want2),
        .send_cue(cue2),.notice(n2),.listening(l2),.can_assign(can2),.update(upd2),
        .journal(j2),.seal_done(sd2),.durable(du2),.open_seen(o2),.target_b(tb2),.storage_stage(ss2),.*);
    wire same={expiry,program_bit,assigned,ticket,step,draft,resident,effects,proposal,
        show,event_out,stage,phase,situation,flow,closed,ready,wr,load_write,bound,confirm,
        launch,wants,send_cue,notice,listening,can_assign,update,journal,seal_done,durable,
        open_seen,target_b,storage_stage}==
        {x2,p2,names2,t2,step2,d2,r2,e2,prop2,sh2,ev2,sg2,ph2,si2,fl2,cl2,re2,write2,
        ld2,b2,y2,ln2,want2,cue2,n2,l2,can2,upd2,j2,sd2,du2,o2,tb2,ss2};
    assign violation=init && (TEST==0?combined || overrun:TEST==1?!same:
            TEST==2? |effects && age==25 : TEST==3?expiry && age==23 :
            TEST==4? |effects && age>25:TEST==5? |effects && age==18 :
            TEST==6? (|effects && age>=40):!same);
endmodule
