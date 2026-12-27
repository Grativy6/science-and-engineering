`include "format.svh"
// Key-independent generator for both tray modes. 32 bits emits singleton
// survivors, 33 bits emits one consecutive descriptor per slope family.
module windows #(parameter integer BITS=32)(
    input wire clk,reset_n,run,
    output reg emit,output wake_block_t item,output wire finished,
    output wire [3:0] section
);
    localparam SLIM=BITS==32;
    localparam FAMILY=0,RANGE=1,OUTPUT_ROW=2,DONE=3;
    reg [1:0] state;
    reg narrow;
    integer p,q,r,w,x,y,t,stop_t;
    reg [35:0] a,b;
    integer u[1:7],v[1:7];

    // Next nonincreasing sequence of differences in the original order.
    function automatic [36:0] successor(input [35:0] seq,input integer n,top,slope);
        integer i,prev,prev2,this_val,inc,last,new_val,at;
        reg [35:0] result;
        begin
            last=0;new_val=0;result=seq;
            prev={29'd0,seq[2:0]};prev2=prev;
            for(i=1;i<=11;i=i+1)begin
                this_val={29'd0,seq[3*i+:3]};
                inc=i==1?slope:prev-prev2;
                if(i<=n && this_val<top && this_val-prev<inc)begin
                    last=i;new_val=this_val+1;
                end
                prev2=prev;prev=this_val;
            end
            for(at=1;at<=11;at=at+1)if(at>=last && at<=n)result[at*3+:3]=new_val[2:0];
            successor={last==0,result};
        end
    endfunction
    function automatic [35:0] flat_seq(input integer n,value);
        integer i;
        begin
            flat_seq=0;
            for(i=0;i<=11;i=i+1)if(i<=n)flat_seq[3*i+:3]=value[2:0];
        end
    endfunction
    function automatic integer top2(input integer s,z);
        top2=s>z?s:z;
    endfunction
    function automatic integer bottom2(input integer s,z);
        bottom2=s<z?s:z;
    endfunction
    // A zero available slope admits zero distance only. All valid t <= 128.
    function automatic integer threshold(input integer gap,slope);
        if(gap<=0)threshold=0;
        else if(slope<=0)threshold=256;
        else threshold=(gap+slope-1)/(slope>0?slope:1);
    endfunction
    wire [36:0] sa=successor(a,narrow?w:r,narrow?w:q-1,q-p);
    wire [36:0] sb=successor(b,narrow?w:r,narrow?w:p-1,q-p);
    integer d,ar,br,b0,a1,b1,x0,y0,x1,y1,lo_t,hi_t,anchor,endpt,spread;
    reg eligible,next_family,next_range;
    integer k,j,imax,up[1:7],vp[1:7],aa,bb,left_edge,right_edge,total;
    reg [111:0] rows;
    always @* begin
        d=q-p;
        ar={29'd0,a[r*3+:3]};br={29'd0,b[r*3+:3]};
        b0={29'd0,b[2:0]};
        a1={29'd0,a[5:3]};b1={29'd0,b[5:3]};
        // For a one-point wide shape the two increments are both zero.
        if(!narrow && r==0)begin a1=0;b1=b0;end
        eligible=narrow || (ar+br>=d*r && ar+br<d*(r+1));
        if(narrow)begin
            x0=a1;y0=b1;
            x1=(a1==0 || (w>=2 && {29'd0,a[8:6]}==2*a1)) ? a1:d;
            y1=(b1==0 || (w>=2 && {29'd0,b[8:6]}==2*b1)) ? b1:d;
        end else begin
            x0=0;y0=b0;
            x1=a1==d?0:p-1-br;
            y1=bottom2(q-1-ar,(b1-b0==d)?b0:q);
        end
        lo_t=top2(top2(1,threshold(8-p+x+y,d)),
                  top2(1+threshold(x,d-a1),threshold(y-b0,d-b1+b0)));
        hi_t=bottom2(threshold(255,q),(255+y)/(q>0?q:1));
        anchor=(t-1)*p+1+x;endpt=t*q-y;
        spread=narrow?w:endpt-anchor;
    end

    // One calculation per *shape*. The max terminates after six increments.
    // Slacks do not depend on any x, y, t, private word or owner choice.
    always @* begin
        imax=narrow?w:r;
        for(k=1;k<=7;k=k+1)begin
            up[k]=0;vp[k]=b0;
            for(j=1;j<=6;j=j+1)begin
                aa={29'd0,a[3*j+:3]};bb={29'd0,b[3*j+:3]};
                if(j<=imax)begin
                    up[k]=top2(up[k],aa-(q-k)*j);
                    vp[k]=top2(vp[k],bb-(k-p)*j);
                end
            end
        end
    end
    integer lane;
    always @* begin
        rows=0;total=0;left_edge=0;right_edge=0;
        for(lane=1;lane<=7;lane=lane+1)begin
            rows[16*(lane-1)+:16]=16'h00ff;
            if(lane>=p && lane<=q)begin
                if(narrow)begin
                    left_edge=top2(u[lane],lane>q-x?1:0);
                    right_edge=w-top2(v[lane],lane<p+y?1:0);
                end else begin
                    left_edge=top2(anchor,(t-1)*lane+1+u[lane])-anchor;
                    right_edge=bottom2(endpt,t*lane-v[lane])-anchor;
                end
                if(left_edge<=right_edge)begin
                    rows[16*(lane-1)+:16]={right_edge[7:0],left_edge[7:0]};
                    total=total+1+right_edge-left_edge;
                end
            end
        end
    end

    assign section=narrow ? 4'd7:4'd6;
    assign finished=state==DONE;
    always @* begin
        item='0;item.possible=1;item.kind=section;item.p=p[2:0];item.q=q[2:0];
        item.last=narrow?0:r[3:0];item.a=a;item.b=b;
        if(SLIM)begin
            emit=run && state==OUTPUT_ROW;
            item.x=x[8:0];item.y=y[8:0];item.trays=narrow?0:t[7:0];
            item.width=spread[7:0];item.span=9'(256-spread);
            item.slots=total[10:0];item.rows=rows;
        end else begin
            // Reserved holes still consume address space. The selector
            // expands the matched member, not the scanner's private inputs.
            emit=run && state==FAMILY && eligible;
            item.width=narrow?w[7:0]:0;
            item.span=narrow?9'(256-w):9'd256;
            item.slots=narrow?11'((w+1)*(d+1)):11'((p+q)*(d+1)/2);
        end
        next_range=(state==RANGE && lo_t>hi_t) ||
                   (state==OUTPUT_ROW && (narrow || t==stop_t));
        next_family=(state==FAMILY && (!SLIM || !eligible || x1<x0 || y1<y0)) ||
                    (next_range && x==x1 && y==y1);
    end

    integer k0;
    always @(posedge clk)begin
        if(!reset_n || !run)begin
            state<=FAMILY;narrow<=0;p<=1;q<=2;r<=0;w<=1;
            x<=0;y<=0;t<=1;stop_t<=0;a<=0;b<=0;
            for(k0=1;k0<=7;k0=k0+1)begin u[k0]<=0;v[k0]<=0;end
        end else if(state==DONE)state<=DONE;
        else if(next_family)begin
            state<=FAMILY;
            if(!sb[36])b<=sb[35:0];
            else if(!narrow && b0+1<p)b<=flat_seq(r,b0+1);
            else if(!sa[36])begin a<=sa[35:0];b<=0;end
            else begin
                a<=0;b<=0;
                if(!narrow && (r+1)*d<=p+q-2)r<=r+1;
                else if(!narrow)begin narrow<=1;w<=1;end
                else if(w<6)w<=w+1;
                else if(p==6 && q==7)state<=DONE;
                else begin
                    if(q==7)begin p<=p+1;q<=p+2;end else q<=q+1;
                    r<=0;narrow<=0;
                end
            end
        end else if(next_range)begin
            if(y<y1)y<=y+1;else begin x<=x+1;y<=y0;end
            state<=narrow?OUTPUT_ROW:RANGE;
        end else case(state)
          FAMILY:begin
              x<=x0;y<=y0;
              for(k0=1;k0<=7;k0=k0+1)begin u[k0]<=up[k0];v[k0]<=vp[k0];end
              state<=narrow?OUTPUT_ROW:RANGE;
          end
          RANGE:begin t<=lo_t;stop_t<=hi_t;state<=OUTPUT_ROW;end
          OUTPUT_ROW:t<=t+1;
          default:state<=DONE;
        endcase
    end
endmodule
