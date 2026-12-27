        // Highest available offset at q and lowest at p tighten the
        // whole family's crate-count limits before generating any digit.
        last_q=0;first_p=0;one_bill=(w==5);
        for(k=1;k<=7;k=k+1)begin
            first[k]=(k-f%k)%k;
            if(k==p)first_p=first[k];
            if(k==q)last_q=w-(w+f)%k;
            if(mask[k] && 2*k-first[k]<6)one_bill=0;
        end
        single_crate=2*q+1-last_q>4*p-first_p;
        two_limit=w>=5 && !single_crate && 4*q+1-last_q>6*p-first_p;
        // With two crates, use the most favorable tray mass at each
        // extreme. A shared bill must be in one of these kg intervals.
        bill_lo=255;bill_hi=0;band_a=0;band_z=0;
        for(kg=2;kg<=4;kg=kg+1)begin
            band_a=(1000*kg-1410)/150+1;
            band_z=(1000*kg-370)/150-w;
            if(band_a<2*q+1-last_q)band_a=2*q+1-last_q;
            if(band_z>4*p-first_p)band_z=4*p-first_p;
            if(band_z>4*q-w)band_z=4*q-w;
            if(band_a<=band_z)begin
                if(band_a<bill_lo)bill_lo=band_a;
                if(band_z>bill_hi)bill_hi=band_z;
            end
        end
        allowed=!(single_crate && w==6);
        if(two_limit && !one_bill && bill_hi==0)allowed=0;
        floor_k=0;ship_cap=0;
        for(k=1;k<=7;k=k+1)begin
            size[k]=1;can_low[k]=0;can_high[k]=0;
            ceiling=2*k-1;
            if(!single_crate && 4*k-2*q+last_q-1>ceiling)ceiling=4*k-2*q+last_q-1;
            if(single_crate && w==5)ceiling=2*k-6;
            if(two_limit)begin
                // Keep an envelope of every possible shipping witness.
                // Later tray checks still use the exact original rows.
                ship_cap=one_bill?2*k-6:-1;
                if(bill_hi>0 && 4*k-bill_lo>ship_cap)ship_cap=4*k-bill_lo;
                if(ceiling>ship_cap)ceiling=ship_cap;
                floor_k=one_bill?0:2*k+1-bill_hi;
                if(first[k]<floor_k)
                    first[k]=first[k]+k*((floor_k-first[k]+k-1)/k);
            end
            if(ceiling>w)ceiling=w;
            if(mask[k])begin
                if(first[k]>ceiling)begin allowed=0;size[k]=0;end
                else size[k]=2*((ceiling-first[k])/k)+1;
                can_low[k]=first[k]==0 && size[k]>0;
                can_high[k]=ceiling==w && (w+f)%k==0;
            end
        end
