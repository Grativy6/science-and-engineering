    // Both narrow axes range over the same sequence list in reverse
    // capacity order. The first pass sums one axis. The next emits one
    // packet per lower shape, containing all original upper shapes.
    integer total_offsets,total_loss,loss,ways_x,cx,axis_k,axis_weight;
    reg ready_axis;
    wake_block_t rectangle;
    always @* begin
        ways_x=x1-x0+1;loss=0;cx=0;
        rectangle='0;rectangle.kind=15;rectangle.possible=1;
        rectangle.p=p[2:0];rectangle.q=q[2:0];rectangle.width=w[7:0];
        rectangle.a=a;rectangle.x=x0[8:0];rectangle.y=x1[8:0];
        rectangle.rows[52:40]=13'(64<<w);
        for(axis_k=1;axis_k<=7;axis_k=axis_k+1)if(axis_k>=p && axis_k<=q)begin
            cx=up[axis_k]==0 ? top2(0,x1-top2(q-axis_k,x0-1)):0;
            loss=loss+ways_x*up[axis_k]+cx;
            rectangle.rows[53+(axis_k-1)*3+:3]=up[axis_k][2:0];
        end
        axis_weight=total_offsets*(ways_x*(d+1)*(w+1)-loss)-ways_x*total_loss;
        rectangle.rows[32:0]=33'(axis_weight*(256-w));
    end
