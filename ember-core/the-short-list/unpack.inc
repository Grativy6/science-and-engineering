        end else if(BITS==32 && packet.kind==15)begin
            // Bits [5:3] encode x, [2:0] encode y. Out-of-range
            // positions are padding and receive no address.
            result=packet;result.kind=7;
            result.x={6'd0,index[5:3]};result.y={6'd0,index[2:0]};
            result.span=9'd256-{1'b0,packet.width};
            valid=index<length && result.x>=packet.x && result.y>=packet.y &&
                  index[5:3]<=packet.rows[77:75] && index[2:0]<=packet.rows[80:78];
            result.rows='0;
            for(j=1;j<=7;j=j+1)begin
                result.rows[16*(j-1)+:16]=16'h00ff;
                if(j>=p && j<=q)begin
                    low={29'd0,packet.rows[33+6*(j-1)+:3]};
                    high={29'd0,packet.rows[36+6*(j-1)+:3]};
                    if(low==0 && j>q-{29'd0,index[5:3]})low=1;
                    if(high==0 && j<p+{29'd0,index[2:0]})high=1;
                    high={24'd0,packet.width}-high;
                    if(low<=high)begin
                        owners=owners+1+high-low;
                        result.rows[16*(j-1)+:16]={high[7:0],low[7:0]};
                    end
                end
            end
            result.slots=owners[10:0];
