        end else if(packet.kind==15)begin
            result=packet;result.kind=7;result.b=shape;
            result.x=ax[8:0];result.y=ay[8:0];
            result.span=9'd256-{1'b0,packet.width};result.rows='0;
            valid=index<length && legal_shape && ax>={23'd0,packet.x} &&
                  ax<={23'd0,packet.y} && ay>=bb0 && ay<=bb1;
            for(j=1;j<=7;j=j+1)begin
                result.rows[16*(j-1)+:16]=16'h00ff;
                if(j>=p && j<=q)begin
                    low={29'd0,packet.rows[53+3*(j-1)+:3]};
                    if(low==0 && j>q-ax)low=1;
                    vmax=j<p+ay?1:0;
                    for(hindex=1;hindex<=6;hindex=hindex+1)begin
                        candidate={29'd0,shape[3*hindex+:3]}-(j-p)*hindex;
                        if(candidate>vmax)vmax=candidate;
                    end
                    high={24'd0,packet.width}-vmax;
                    if(low<=high)begin
                        owners=owners+1+high-low;
                        result.rows[16*(j-1)+:16]={high[7:0],low[7:0]};
                    end
                end
            end
            result.slots=owners[10:0];
