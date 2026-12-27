// On the FAMILY edge count the entire accepted narrow rectangle.
// The original bounds remain independent of the selected word.
integer nk,nx,ny,loss_x,loss_y,weight_rows;
wake_block_t rectangle;
always @* begin
    nx=x1-x0+1;ny=y1-y0+1;loss_x=0;loss_y=0;weight_rows=0;
    rectangle='0;
    rectangle.kind=15;rectangle.possible=1;
    rectangle.p=p[2:0];rectangle.q=q[2:0];rectangle.width=w[7:0];
    rectangle.a=a;rectangle.b=b;rectangle.x=x0[8:0];rectangle.y=y0[8:0];
    rectangle.rows[77:75]=x1[2:0];rectangle.rows[80:78]=y1[2:0];
    rectangle.span=64;
    for(nk=1;nk<=7;nk=nk+1)if(nk>=p && nk<=q)begin
        // Each zero correction loses one slot beyond its clipping boundary.
        loss_x=up[nk]==0 ? top2(0,x1-top2(q-nk,x0-1)):0;
        loss_y=vp[nk]==0 ? top2(0,y1-top2(nk-p,y0-1)):0;
        weight_rows=weight_rows+nx*ny*(w+1-up[nk]-vp[nk])-ny*loss_x-nx*loss_y;
        rectangle.rows[33+(nk-1)*6+:3]=up[nk][2:0];
        rectangle.rows[36+(nk-1)*6+:3]=vp[nk][2:0];
    end
    rectangle.rows[32:0]=33'(weight_rows*(256-w));
end
