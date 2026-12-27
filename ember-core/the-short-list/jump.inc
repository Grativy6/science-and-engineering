// Earliest next left endpoint, right endpoint, and first offset fitting
// each row. Every necessary condition supplies a lower bound on the step.
integer ij,dist_l,dist_h,span_gap,delta_l,delta_h,phase_step;
reg omit_mask;
always @* begin
    omit_mask=2*q+1-w>4*p && (w==6 || (w==5 && p<3));
    dist_l=8;dist_h=8;span_gap=1;delta_l=0;delta_h=0;
    for(ij=1;ij<=7;ij=ij+1)if(mask[ij])begin
        delta_l=ij-f%ij;
        delta_h=ij-(f+w)%ij;
        if(dist_l>delta_l)dist_l=delta_l;
        if(dist_h>delta_h)dist_h=delta_h;
        if(span_gap<delta_l-w)span_gap=delta_l-w;
    end
    phase_step=dist_l>dist_h?dist_l:dist_h;
    if(phase_step<span_gap)phase_step=span_gap;
end

// In a single crate, unanimous tray counts are either one or two.
// A two-tray assignment selects exactly one offset in each row. It
// changes only after the base crosses a distinct k-first[k] threshold.
integer ik,ih,first_zero,upper_two,last_forced,last_high,last_free,b_min,b_max,removed;
reg right_fixed;
reg [7:0] thresholds;
always @* begin
    first_zero=8;upper_two=255-w;last_forced=0;last_high=0;last_free=0;
    right_fixed=0;thresholds=0;ih=0;
    for(ik=1;ik<=7;ik=ik+1)if(mask[ik])begin
        ih=ik-first[ik];
        if(first[ik]==0 && ik<first_zero)first_zero=ik;
        if(upper_two>ik+ih)upper_two=ik+ih;
        if(size[ik]==3)begin
            thresholds[ih]=1;
            if(last_free<ih)last_free=ih;
            if(can_high[ik] && last_high<ih)last_high=ih;
        end else begin
            if(last_forced<ih)last_forced=ih;
            if(first[ik]==w)right_fixed=1;
        end
    end
    b_min=1+(first_zero>last_forced?first_zero:last_forced);
    b_max=right_fixed?last_free:last_high;
    if(upper_two<b_max)b_max=upper_two;
    // Count the all-first row once. Excluding it from the two-tray
    // interval avoids counting it twice when both bases are available.
    removed=right_fixed?1:0;
    if(b_min<=b_max)begin
        removed=removed+1;
        for(ik=1;ik<=7;ik=ik+1)
            if(thresholds[ik] && ik>=b_min && ik<b_max)removed=removed+1;
    end
end
