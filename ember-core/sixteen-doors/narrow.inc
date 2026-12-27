    // Expand the shape-major rank directly, keeping x before y.
    // Each of the six x slots gets a variable number of y slots.
    integer band_rank,first,ys,how_many,raw_first,here,nw;
    reg chosen_shape;
    always @* begin
        nw={24'd0,packet.width};
        left_rank=0;ax={23'd0,packet.x}+{19'd0,index}/6;ay=0;
        chosen_shape=0;band_rank={19'd0,index};raw_first=0;here=0;
        ys=1;how_many=0;
        for(first=0;first<=6;first=first+1)if(first<=nw)begin
            // Empty, singleton 1, longer initial runs of ones, then 2..W.
            if(first==0)begin ys=1;how_many=1;end
            else if(first==1)begin ys=6;how_many=1;end
            else begin
                ys=7-first;
                how_many=1<<(nw-first);
                if(first==2 && nw>=4)how_many=nw-1+(1<<(nw-4));
            end
            if(!chosen_shape && band_rank<6*ys*how_many)begin
                here=band_rank%(6*ys);
                left_rank=raw_first+band_rank/(6*ys);
                // Only the chain 2,3,4,... can continue a prefix 2,3.
                if(first==2 && nw>=4 && band_rank/(6*ys)>=nw-1)
                    left_rank=left_rank+(1<<(nw-3))-(nw-2);
                ax={23'd0,packet.x}+here/ys;
                ay=first+here%ys;
                chosen_shape=1;
            end
            if(!chosen_shape)band_rank=band_rank-6*ys*how_many;
            if(first==1 && nw>=2)begin
                ys=BITS==32 ? 1:6;
                if(!chosen_shape && band_rank<6*ys*(nw-1))begin
                    left_rank=2+band_rank/(6*ys);
                    ax={23'd0,packet.x}+(band_rank/ys)%6;
                    ay=1+band_rank%ys;chosen_shape=1;
                end
                if(!chosen_shape)band_rank=band_rank-6*ys*(nw-1);
            end
            raw_first=raw_first+(first==0?1:(1<<(nw-first)));
        end
