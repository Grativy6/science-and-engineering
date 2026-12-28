// Witnesses count enabled reader steps and all island edges separately.
// A registered lamp high is a start. Preserve its name across cold resets.
    reg [5:0] real_age,reader_age;
    reg counting,ref_lost,blocked;
    reg [1:0] grants=0,started=0;
    reg preceding=0,expired_seen=0;
    always @(posedge clk)begin
        if(!run || (reader_step && launch))begin
            real_age<=0;reader_age<=0;counting<=0;ref_lost<=0;blocked<=0;expired_seen<=0;
        end else if(vote)begin
            counting<=1;real_age<=0;reader_age<=0;ref_lost<=!ref_ok;blocked<=0;
        end else if(counting)begin
            if(real_age<63)real_age<=real_age+1'b1;
            if(reader_step && reader_age<63)reader_age<=reader_age+1'b1;
            if(!ref_ok)ref_lost<=1;
            if(reader_step && phase==4 && !approval)blocked<=1;
            if(reader_step && expiry)expired_seen<=1;
        end
        preceding<=reader_step;
        if(vote)grants<=grants | addr;
        if(|lamp)started<=lamp==1 ? 1:2;
    end
    wire [1:0] recipient_seen;
    seven_read readback(raw^(7'b1<<observer_index),recipient_seen);
    wire [1:0] action=lamp==1?1:lamp==8?2:0;
    wire [1:0] last=|action?action:started;
    wire named_bad=|(recipient_seen & ~grants) || (|last && last!=recipient_seen);
    wire no_authority=|lamp && (lamp!=effects || lamp!=route || !releasable ||
        !counting || reader_age<18 || reader_age>25 || real_age>31 ||
        blocked || ref_lost || !ref_ok || !preceding || expired_seen);
    wire repeat_start=|started && |lamp;
    wire bad_store=(|program_bit && (!reader_step || !used || !wr || !run ||
        !cmd_ready || occupied || ack || !readable || |(program_bit&(program_bit-1'b1)))) ||
        (|started && (open_seen || vote || |program_bit));
    wire bad_enable=vote!=(reader_step && confirm);
    wire wrong=bad_enable || named_bad || no_authority || repeat_start || bad_store ||
        (reader_step && ((launch && (!active || wants!=local_score)) || (send_cue && !at_start) ||
        (confirm && (!approval || proposal!=route || !button || used || journal!=19'h01401)) ||
        (|proposal && !confirm) || (wr && (!used || update!=expected))));
    assign violation=init && (TEST==0 ? wrong :
        TEST==1 ? lamp[0] && real_age==31 && reader_age==25 :
        TEST==2 ? lamp[3] && real_age==18 :
        TEST==3 ? (|lamp && real_age>31) :
        TEST==4 ? repeat_start :
        TEST==5 ? (|lamp && ref_lost) :
        TEST==6 ? (|effects && real_age>=32 && !lamp && !ref_lost && !(|started)) :
        TEST==7 ? (counting && !reader_step && |effects && !lamp && |started) :
        |effects && |lamp && !reader_step);
endmodule
