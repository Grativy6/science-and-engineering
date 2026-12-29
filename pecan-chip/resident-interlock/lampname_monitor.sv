// Checks the custody of already verified data. Signatures and entropy
// are external assumptions. All 128 challenge bits remain symbolic.
module lampname_audit #(parameter integer TEST=0)(
 input wire clk,power,arm,release_req,cancel,offer,
 input wire [1:0] target,signed_by,source,for_lamp,
 input wire [127:0] challenge,returned_turn,input wire [4:0] observed,
 output wire bad
);
    reg init=0;always @(posedge clk)init<=1;
    wire run=init && power;
    wire accept,complete,confirmed,open;
    wire [1:0] have;
    wire [4:0] a,b;
    lampname_check reader(.*);
    reg offered=0,saw_release=0,abandoned=0;
    reg [127:0] original;
    reg [1:0] name;
    reg took_a=0,took_b=0;
    reg [4:0] saved_a,saved_b;
    always @(posedge clk)begin
        if(!run)begin
            offered<=0;saw_release<=0;abandoned<=0;took_a<=0;took_b<=0;
        end else begin
            if(arm && !offered)begin original<=challenge;name<=target;offered<=1;end
            if(release_req && offered && target==name)saw_release<=1;
            if(cancel || (arm && (offered || release_req)) ||
               (release_req && (!offered || target!=name || saw_release)))abandoned<=1;
            if(accept && signed_by==1)begin took_a<=1;saved_a<=observed;end
            if(accept && signed_by==2)begin took_b<=1;saved_b<=observed;end
        end
    end
    wire wrong=accept && (!offer || cancel || arm || release_req ||
       !offered || !saw_release || abandoned || original==0 || returned_turn!=original ||
       for_lamp!=name || source!=signed_by || !(signed_by==1 || signed_by==2) ||
       (signed_by==1 && took_a) || (signed_by==2 && took_b));
    wire exact=took_a && took_b &&
        ((name==1 && saved_a==9 && saved_b==0) || (name==2 && saved_a==0 && saved_b==9));
    wire drift=have!={took_b,took_a} || complete!=(took_a && took_b) ||
       (took_a && a!=saved_a) || (took_b && b!=saved_b) || confirmed!=exact;
    assign bad=run && (TEST==0 ? wrong||drift :
       TEST==1 ? confirmed && name==1 :
       TEST==2 ? confirmed && name==2 :
       TEST==3 ? open && offer && signed_by==1 && source==1 && for_lamp==name &&
                  returned_turn!=original && !accept && !cancel && !arm && !release_req && !have :
       TEST==4 ? complete && a==9 && b==9 && !confirmed :
       TEST==5 ? open && have==2 && offer && signed_by==2 && source==2 &&
                  returned_turn==original && for_lamp==name && !accept && !cancel && !arm && !release_req :
       TEST==6 ? saw_release && abandoned && !complete && !accept && offer :
       1'b0);
endmodule

// Only the validity and immutable header of each module are projected
// here. The previous optical monitor separately checks pickup history.
module lampname_tags #(parameter integer TEST=0)(
 input wire clk,power,arm,release_req,input wire [1:0] target,
 input wire [127:0] challenge,output wire bad
);
    reg init=0;always @(posedge clk)init<=1;
    wire run=init && power;
    wire va,vb;
    wire [136:0] sa,sb;
    lampname_origin #(.ID(1)) one(clk,run,arm,release_req,1'b0,1'b0,target,challenge,va,sa);
    lampname_origin #(.ID(2)) two(clk,run,arm,release_req,1'b0,1'b0,target,challenge,vb,sb);
    reg vote=0,launched=0;
    reg [1:0] who;reg [127:0] saved;
    always @(posedge clk)begin
        if(!run)begin vote<=0;launched<=0;end
        else begin
            if(arm && !vote)begin vote<=1;who<=target;saved<=challenge;end
            if(vote && release_req && target==who)launched<=1;
        end
    end
    wire wrong=va!=vb || sa[6:5]!=1 || sb[6:5]!=2 ||
        (va && (!vote || !launched || !saved || (who!=1 && who!=2) ||
          sa[136:7]!={saved,who} || sb[136:7]!={saved,who}));
    assign bad=run && (TEST==0 ? wrong : va && vb && saved!=challenge && who!=target);
endmodule
