        // General format only. The PREP edge counts one whole family.
        // Forbid neither extreme, low, high, then both. An eligible row
        // is free, forced to a single slot, or removed entirely.
        if(state==PREP && single_crate && phase_ok && f<limit)begin
            for(exclude=0;exclude<4;exclude=exclude+1)begin
                ways_here=1;slots_here=count;
                for(kc=1;kc<=7;kc=kc+1)if(mask[kc])begin
                    ban_l=exclude[0] && can_low[kc];
                    ban_h=exclude[1] && can_high[kc];
                    if((ban_l && ban_h) || ((ban_l || ban_h) && size[kc]==1))begin
                        ways_here=0;slots_here=0;
                    end else if(!ban_l && !ban_h && size[kc]==3)begin
                        slots_here=3*slots_here+ways_here;
                        ways_here=3*ways_here;
                    end
                end
                if(exclude==1 || exclude==2)group_slots=group_slots-slots_here;
                else group_slots=group_slots+slots_here;
            end
            item='0;item.kind=14;item.possible=1;item.width=w[7:0];
            item.rows[32:0]=33'(group_slots*(256-w));
            item.rows[39:33]=mask[7:1];
            for(kc=1;kc<=7;kc=kc+1)begin
                item.rows[39+kc]=mask[kc] && size[kc]==3;
                item.rows[47+(kc-1)*3+:3]=first[kc][2:0];
            end
            emit=group_slots>0;
        end
