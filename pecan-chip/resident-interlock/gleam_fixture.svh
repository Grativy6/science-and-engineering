    // Transfer from driver to aperture, pickup and return cable.
    // Only the two detector pins and the return interface reach the new RTL.
    integer optics,threshold,lag,link_mode,person;
    wire [1:0] light_bus={lamp[3],lamp[0]};
    reg [1:0] latched_light,extra,history,eye;
    always @(light_bus or watch)begin
        if(!watch)latched_light=0; else if(|light_bus)latched_light=light_bus;
    end
    always @(launch_contact)begin
        if(optics==8)begin #620;extra=person;#3;extra=0;end
        if(optics==9)begin #740;extra=person;#3;extra=0;end
    end
    wire [1:0] emitted=!watch || optics==1 || optics==7 ? 0 :
         optics==2 ? {light_bus[0],light_bus[1]} :
         optics==3 && |light_bus ? 3 : optics==6 ? latched_light : (light_bus|extra);
    wire [1:0] exposed=optics==4 ? 0 :
         optics==5 ? {emitted[0],emitted[1]} :
         optics==7 ? light_bus : emitted;
    // Isolated pulses must be longer than threshold. Transport after
    // qualification preserves width. Sweep points never straddle a tie.
    always @(exposed)history<=#(threshold) exposed;
    wire [1:0] qualified_light=threshold==0 ? exposed : (exposed & history);
    always @(qualified_light)eye<=#(lag) qualified_light;
    integer stamp_face,stamp_eye;
    always @(emitted)if(watch)begin
        stamp_face=$time;
        $display("face %0d %0d %0d",t,stamp_face-zero,emitted);
    end
    always @(eye)if(watch)begin
        stamp_eye=$time;
        $display("saw %0d %0d %0d",t,stamp_eye-zero,eye);
    end
    wire [5:0] word;
    wire ready_mail,got,mail_error,confirmed,flip;
    wire [4:0] record;
    // Use the driven row timestamp. Reading the file for the next row
    // happens between simulated samples and cannot move a clock edge.
    integer now_slot;
    wire observer_ok=!(link_mode==8 && now_slot==945);
    wire [5:0] cable,old_word;
    wire ready_in,fast_flip,slow_flip;
    assign #40 cable=word;
    assign #40 ready_in=ready_mail;
    assign #40 fast_flip=flip;
    assign #300 slow_flip=flip;
    wire reply_flip=link_mode==11 ? slow_flip : fast_flip;
    assign old_word=person==1?6'b101001:6'b110010;
    wire incoming=link_mode==1 ? (ready_in && now_slot>=1080) :
                  link_mode==2 ? 0 : link_mode==6 && now_slot==940 ? 1 :
                  link_mode==7 && now_slot>=1040 ? 0 : ready_in;
    wire [5:0] payload=link_mode==4 ? (cable^6'b1) :
                  link_mode==5 && now_slot>=1040 ? (cable^6'b11) :
                  link_mode==9 ? old_word :
                  link_mode==10 ? (now_slot>=1040 ? ~old_word : old_word) : cable;
    wire returned_ack=got && link_mode!=3;
