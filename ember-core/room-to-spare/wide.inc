            // Inserted into the compact OUTPUT_ROW path in windows.sv.
            // Starting here, row lengths stay fixed for the rest of the run.
            if(pack_wide)begin
                item.kind=13;item.span=9'(stop_t-t+1);
                item.rows='0;
                item.rows[32:0]=33'(total*(stop_t-t+1)*
                    (2*(256-spread)-(stop_t-t)*(q-p))/2);
                for(pack_k=0;pack_k<7;pack_k=pack_k+1)begin
                    item.rows[33+pack_k*11+:8]=rows[pack_k*16+:8];
                    item.rows[41+pack_k*11+:3]=3'(rows[pack_k*16+8+:8]-rows[pack_k*16+:8]);
                end
            end
