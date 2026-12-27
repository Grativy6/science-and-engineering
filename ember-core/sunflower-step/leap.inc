    // Math Workshop's public jump. The lower bounds depend only on the
    // current shape and cursor. The full predicate is evaluated at landing.
    localparam integer PASSES=1;
    localparam integer TIGHTEN=0;
    function automatic integer leap(input integer s,bits,width_arg,q_arg);
        integer j0,left_wait,right_wait,row_wait,gap,far_gap,v;
        begin
            left_wait=8;right_wait=8;row_wait=0;
            for(j0=1;j0<=7;j0=j0+1)if(bits[j0])begin
                // Never take a signed negative remainder.
                gap=(j0-(s%j0))%j0;
                far_gap=(j0-((s+width_arg)%j0))%j0;
                if(gap<left_wait)left_wait=gap;
                // Optional: a high endpoint has to fit one of the two
                // public ceilings. This is independent of the phase tested.
                if((TIGHTEN==0 || 2*j0>width_arg || 2*j0>q_arg) && far_gap<right_wait)
                    right_wait=far_gap;
                if(gap>width_arg && gap-width_arg>row_wait)row_wait=gap-width_arg;
            end
            v=left_wait>right_wait?left_wait:right_wait;
            leap=s+(v>row_wait?v:row_wait);
        end
    endfunction
    integer pass,landing;
    always @* begin
        landing=state==SETUP?0:f+1;
        // Serial lower-bound arithmetic only. Later steps depend on the
        // preceding value. No other phase gets a full test on this edge.
        for(pass=0;pass<PASSES;pass=pass+1)
            landing=leap(landing,mask,w,q);
        if(landing>=limit)landing=limit;
    end
