        // On idle local ticks only cancellation and age advance. A veto
        // never creates a vote, a memory command, or progress to a card.
        else if(!reader_step)begin
            if(reviewing)begin
                age<=age+1'b1;
                if(!sample_ok || !intact || button || age==LAST ||
                    (state==PRESENT && |seen && !acknowledged) ||
                    (state==ARM && !acknowledged))state<=OVER;
            end
        end else if(!bound)begin state<=COLLECT;age<=0;copy<=0;end
