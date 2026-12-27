    // Unrank a preorder traversal of all subsets of 1..W. Each selected
    // value is one more positive cumulative height. Invalid slope paths
    // remain padding. A packet spans at most 64 such subsets times 8x8.
    integer left_rank,depth,cut,room,prev_step,previous,inc,bb0,bb1;
    integer ax,ay,vmax,hindex,candidate;
    reg legal_shape;
    reg [35:0] shape;
    always @* begin
        shape='0;legal_shape=1;
        left_rank={26'd0,index[11:6]};depth=0;previous=0;
        prev_step={29'd0,packet.q}-{29'd0,packet.p};
        inc=0;room=0;
        for(cut=1;cut<=6;cut=cut+1)if(cut<={24'd0,packet.width})begin
            room=1<<({24'd0,packet.width}-cut);
            if(left_rank>room)left_rank=left_rank-room;
            else if(left_rank>0)begin
                left_rank=left_rank-1;
                inc=cut-previous;
                if(inc>prev_step)legal_shape=0;
                prev_step=inc;previous=cut;depth=depth+1;
                shape[3*depth+:3]=cut[2:0];
            end
        end
        for(cut=1;cut<=6;cut=cut+1)if(cut>depth && cut<={24'd0,packet.width})
            shape[3*cut+:3]=previous[2:0];
        bb0={29'd0,shape[5:3]};
        bb1=(bb0==0 || (packet.width>=2 && {29'd0,shape[8:6]}==2*bb0))?
            bb0:{29'd0,packet.q}-{29'd0,packet.p};
        ax={29'd0,index[5:3]};ay={29'd0,index[2:0]};
    end
