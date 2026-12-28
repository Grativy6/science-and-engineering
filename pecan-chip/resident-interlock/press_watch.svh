    // A separate sampled observer, clocked even on pauses. Reconstruct
    // approval from a blank, low matching card and a later rising press.
    reg watching,blank_seen,plate_seen,prior_low,stale,taken,interrupted;
    reg [3:0] local_age;
    reg met_pause,showed_wrong,was_held;
    wire offer=reader_step && phase==0 && flow==3 && ready;
    wire agreement=show==route && seen==route && |route && sample_ok && ref_ok;
    wire fresh=watching && blank_seen && plate_seen && prior_low && agreement &&
             !stale && !taken && local_age<8 && button;
    always @(posedge clk)begin
        if(!run || (reader_step && launch))begin
            watching<=0;blank_seen<=0;plate_seen<=0;prior_low<=0;stale<=0;
            taken<=0;interrupted<=0;local_age<=0;met_pause<=0;showed_wrong<=0;was_held<=0;
        end else if(offer)begin
            watching<=1;local_age<=0;stale<=button || !sample_ok || !ref_ok;
            blank_seen<=0;plate_seen<=0;prior_low<=0;met_pause<=0;showed_wrong<=0;was_held<=0;
        end else if(watching && !taken)begin
            if(local_age<8)local_age<=local_age+1'b1;
            if(!reader_step)met_pause<=1;
            if(!reader_step && button && plate_seen)begin
                was_held<=1;
                if(|seen && seen!=show && sample_ok && ref_ok)showed_wrong<=1;
            end
            if(!sample_ok || !ref_ok || (button && !vote) ||
             (blank_seen && |seen && seen!=route) || (plate_seen && !agreement))stale<=1;
            if(reader_step && !button && sample_ok && ref_ok && !seen && !show)blank_seen<=1;
            if(reader_step && !button && blank_seen && agreement)plate_seen<=1;
            prior_low<=agreement && !button;
            if(vote)taken<=fresh;
        end else if(taken && !agreement)interrupted<=1;
    end
    wire foul=vote && !fresh;
    wire lost=|lamp && (!taken || interrupted);
    wire early_write=|program_bit && !taken;
    assign violation=init && (TEST==0 ? wrong || foul || lost || early_write :
        TEST==1 ? vote && fresh && met_pause && local_age==7 :
        TEST==2 ? lamp[3] && met_pause && real_age==31 && reader_age==25 :
        TEST==3 ? lamp[0] && showed_wrong :
        TEST==4 ? vote && local_age>=8 :
        TEST==5 ? vote && was_held && !prior_low :
        TEST==6 ? |lamp && interrupted :
        TEST==7 ? vote && local_age==7 && !met_pause :
        TEST==8 ? |lamp && met_pause && reader_age==18 && !interrupted :
        TEST==9 ? |effects && !lamp && interrupted && !ref_lost : 1'b0);
endmodule
