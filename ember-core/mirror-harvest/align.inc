    // An independent factor appears only once among capacities 1..7.
    // Peel it from the surviving extrema, but keep its original owners.
    integer prime,short_period,reduced,height_bits,ht,run_length;
    integer next_mass,dm,mm,distance,delta,first_y,next_possible;
    integer small_n,large_n,z,slot_sum,lo_y,hi_y;
    function automatic integer triangle(input integer x);
        triangle=x>0 ? x*(x+1)/2 : 0;
    endfunction
    always @* begin
        prime=survivors[7]?7:(survivors[5]?5:0);
        reduced=survivors & ~(1<<prime);
        short_period=cycle_length(reduced);
        height_bits=0;
        for(ht=0;ht<9;ht=ht+1)
            if(L>(1<<ht))height_bits=ht+1;
        run_length=1;
        if(regular)run_length=smaller(255/(q>0?q:1)-t+1,7424>>height_bits);

        // At least one row needs a positive shift. The least possible
        // positive shift arises first at the smallest active capacity.
        next_mass=t+1;distance=(q>p)?q-p:1;
        next_possible=(14*p+5+distance-1)/distance;
        if(next_mass<next_possible)next_mass=next_possible;
        delta=0;first_y=0;dm=0;
        for(mm=1;mm<=7;mm=mm+1)if(mask[mm] && mm<q)begin
            delta=q-mm;
            first_y=delta*(t+1)-q+1;
            dm=first_y>0?(first_y+15*mm+3)/(15*mm+4):0;
            next_possible=dm>0?(dm*(15*mm+4)-mm+1+delta-1)/(delta>0?delta:1):0;
            if(next_mass<next_possible)next_mass=next_possible;
        end
    end

    // One reduced phase per edge. Sum the tails of the missing row
    // using triangular numbers, removing any all-equal phase.
    integer jk;
    always @* begin
        small_n=256;large_n=0;z=0;slot_sum=0;
        for(jk=1;jk<=7;jk=jk+1)if(reduced[jk])begin
            z=t*jk-ph%jk;
            if(z<small_n)small_n=z;
            if(z>large_n)large_n=z;
        end
        lo_y=(t-1)*prime+1;
        hi_y=smaller(255,t*prime);
        if(large_n<=255)begin
            if(prime==0)slot_sum=large_n>small_n?256-large_n+small_n:0;
            else if(hi_y>=lo_y)begin
                slot_sum=(hi_y-lo_y+1)*(256-large_n+small_n)
                    -triangle(small_n-lo_y)+triangle(small_n-hi_y-1)
                    -triangle(hi_y-large_n)+triangle(lo_y-1-large_n);
                if(small_n==large_n && small_n>=lo_y && small_n<=hi_y)
                    slot_sum=slot_sum-256;
            end
        end
    end
