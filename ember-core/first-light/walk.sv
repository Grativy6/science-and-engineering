`include "format.svh"
// The search has no secret input. Each output describes a consecutive
// interval in the original No Catalog order, including any reserved holes.
module walk #(parameter integer BITS=32)(
    input wire clk,reset_n,start,
    output reg emit, output wake_block_t item, output wire finished,
    output reg [4:0] phase, output reg [3:0] section
);
    localparam SLIM=BITS==32;
    localparam IDLE=0,SIMPLE=1,MASK=2,MASS=3,ALIGN=4,PERIOD=5,SPARE=6,
        WIDE_SET=7,NARROW_SET=8,PROFILE=9,WAIT_PROFILE=10,NEXT_PROFILE=11,
        BOX_MASK=12,BOX_PHASE=13,GRID=14,CHECK_T=15,CHECK_C=16,CHECK_BILL=17,
        NEXT_GRID=18,DONE=19;
    integer kind,w,mask,p,q,x,y,t,r,ph,period_value,j,base,finish;
    reg [35:0] a,b;
    integer z[1:7];
    function automatic integer least_period(input integer bits);
        integer v;
        begin
            if(bits[4])v=4;else if(bits[2]||bits[6])v=2;else v=1;
            if(bits[3]||bits[6])v=v*3;
            if(bits[5])v=v*5;
            if(bits[7])v=v*7;
            least_period=v;
        end
    endfunction
    function automatic integer min2(input integer u,v);
        min2=u<v?u:v;
    endfunction
    function automatic integer ceildiv(input integer u,v);
        ceildiv=(u+v-1)/(v==0?1:v);
    endfunction
    function automatic integer bill(input integer n,c,k);
        bill=(150*n+40*ceildiv(n,k)+125*c+999)/1000;
    endfunction
    // Successor for a fixed-length integer partition in the published
    // lexicographic order. Increment the last admissible difference and
    // set the later differences to zero. The carry bit marks exhaustion.
    function automatic [36:0] next_seq(input [35:0] seq,input integer n,top,slope);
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
            next_seq={last==0,result};
        end
    endfunction
    function automatic [35:0] flat_seq(input integer n,value);
        integer i;
        begin
            flat_seq=0;
            for(i=0;i<=11;i=i+1)if(i<=n)flat_seq[3*i+:3]=value[2:0];
        end
    endfunction
    integer mask_low,mask_high,members,active_mask,period_len,top_period,limit_phase,period_mask;
    integer k,g,v,anchor_t,stock[1:7],smallest,largest,anchor_width;
    integer spare_count,first,low_end,high_end;
    integer grid_size[1:7],grid_l[1:7],grid_h[1:7],pivot,ways,lo,hi,lb,hb;
    integer boxes,step_t,step_h,invoice_l,invoice_h;
    reg grid_ok,reach_l,reach_h,phase_l,phase_h,anchor_ok,spare_ok,box_next;
    reg [111:0] grid_rows,anchor_rows;
    wire narrow=kind==7;
    wire [36:0] sa=next_seq(a,narrow?w:r,narrow?w:q-1,q-p);
    wire [36:0] sb=next_seq(b,narrow?w:r,narrow?w:p-1,q-p);
    wire [31:0] ar={29'b0,a[3*r+:3]},br={29'b0,b[3*r+:3]};
    wire [31:0] a1={29'b0,a[5:3]},b1={29'b0,b[5:3]};
    wire [31:0] left_stock=(t-1)*p+1+x;
    wire [31:0] right_stock=q*t-y;
    wire interval_ok=narrow || (right_stock<=255 && $signed(right_stock)-$signed(left_stock)>=7);
    wire go=SLIM && phase==PROFILE && interval_ok;
    wire geometry_done,geometry_ok;
    wire [111:0] geometry_rows;
    wire [31:0] occupancy;
    generate if(SLIM)begin: constrained
        envelopes bounds(clk,reset_n,go,narrow,p,q,w,x,y,t,r,a,b,geometry_done,
                         geometry_ok,geometry_rows,occupancy);
    end else begin: broad
        assign geometry_done=0;assign geometry_ok=0;
        assign geometry_rows=0;assign occupancy=0;
    end endgenerate
    assign finished=phase==DONE;

    // Capacity masks here use bits 1..7. A one-bit mask is excluded.
    always @* begin
        mask_low=8;mask_high=1;members=0;period_mask=0;active_mask=0;
        for(k=1;k<=7;k=k+1)begin
            if(mask[k])begin
                mask_high=k;members=members+1;if(k<mask_low)mask_low=k;
            end
            if(k>=p)begin
                active_mask[k]=1;
                if(period_value%k==0)period_mask[k]=1;
            end
        end
        period_len=least_period(mask);
        top_period=least_period(active_mask);
        limit_phase=min2(period_value,255-w+p);
        if(period_value!=top_period)limit_phase=min2(limit_phase,255-w+p-period_value);
        // Anchor arithmetic is only active in two phases.
        g=0;smallest=256;largest=0;anchor_ok=1;anchor_t=0;v=0;
        anchor_rows=0;
        if(phase==MASS)g=150*y+40*ceildiv(y,mask_high);
        for(k=1;k<=7;k=k+1)begin
            stock[k]=0;
            if(mask[k] && (phase==MASS||phase==ALIGN))begin
                if(phase==MASS)begin
                    anchor_t=ceildiv(g,150*k+40);
                    v=g-40*anchor_t;
                    if(v<0 || v%150!=0)anchor_ok=0;
                    stock[k]=v/150;
                    if(150*stock[k]+40*ceildiv(stock[k],k)!=g)anchor_ok=0;
                end else stock[k]=t*k-ph%k;
                if(stock[k]>255)anchor_ok=0;
                if(stock[k]<smallest)smallest=stock[k];
                if(stock[k]>largest)largest=stock[k];
            end
        end
        anchor_width=largest-smallest;
        if(anchor_width<=0)anchor_ok=0;
        for(k=1;k<=7;k=k+1)begin
            anchor_rows[(k-1)*16+:16]=mask[k] ? {2{8'(stock[k]-smallest)}} : 16'h00ff;
        end
        spare_count=0;reach_l=0;reach_h=0;first=0;
        for(k=1;k<=7;k=k+1)if(phase==SPARE && period_mask[k])begin
            first=(k-ph%k)%k;
            if(first<=w)spare_count=spare_count+1+(w-first)/k;
            if(first==0)reach_l=1;
            if((w+ph)%k==0)reach_h=1;
        end
        spare_ok=reach_l && reach_h && ph<limit_phase &&
            !(SLIM && p==1 && w>6 && period_value%7==0 && period_value!=420 &&
              ph!=0 && (w+ph)%7!=0);
        // The crate generator enumerates only offsets congruent at phase ph.
        // z[k] is an ordered pair choice. The highest capacity changes first.
        phase_l=0;phase_h=0;grid_ok=1;ways=0;pivot=0;grid_rows=0;
        lo=256;hi=0;lb=0;hb=255-w;low_end=0;high_end=0;
        boxes=(phase==CHECK_T)?0:1;
        step_t=boxes==0?j-1:2*(j-1);
        step_h=boxes==0?j:2*j;
        for(k=1;k<=7;k=k+1)begin
            grid_size[k]=1;grid_l[k]=0;grid_h[k]=0;
            grid_rows[(k-1)*16+:16]=16'h00ff;
            if(mask[k] && phase>=BOX_PHASE && phase<=NEXT_GRID)begin
                first=(k-ph%k)%k;
                if(first==0)phase_l=1;
                if((w+ph)%k==0)phase_h=1;
                if(first>w)grid_ok=0;
                grid_size[k]=first>w?0:2*((w-first)/k)+1;
                if(z[k]+1<grid_size[k])pivot=k;
                grid_l[k]=first+(z[k]>>1)*k;
                grid_h[k]=grid_l[k]+(z[k][0]?k:0);
                grid_rows[(k-1)*16+:16]={grid_h[k][7:0],grid_l[k][7:0]};
                ways=ways+1+(z[k][0]?1:0);
                if(grid_l[k]<lo)lo=grid_l[k];
                if(grid_h[k]>hi)hi=grid_h[k];
                if(grid_l[k]==0)low_end=k;
                if(grid_h[k]==w && high_end==0)high_end=k;
                if(step_t*k+1-grid_l[k]>lb)lb=step_t*k+1-grid_l[k];
                if(step_h*k-grid_h[k]<hb)hb=step_h*k-grid_h[k];
            end
        end
        invoice_l=bill(base,j,low_end);
        invoice_h=bill(base+w,j,high_end);
        box_next=(phase==CHECK_C && !SLIM && lb<=hb) ||
                 (phase==CHECK_BILL && invoice_l==invoice_h);
    end

    always @* begin
        emit=0; item='0;item.possible=1;section=kind[3:0];
        item.kind=kind[3:0];
        case(phase)
          SIMPLE:begin
              emit=1;item.width=w[7:0];item.p=1;item.q=7;
              item.slots=11'(7*(w+1));item.span=9'(256-w);
          end
          MASS,ALIGN:begin
              item.kind=phase==MASS?3:4;
              emit=!SLIM || anchor_ok;
              item.slots=members[10:0];item.possible=anchor_ok;
              item.span=SLIM?9'(256-anchor_width):9'd256;
              item.width=anchor_width[7:0];item.rows=anchor_rows;
          end
          SPARE:begin
              emit=spare_ok; item.p=p[2:0];item.x=period_value[8:0];item.y=ph[8:0];
              item.width=w[7:0];item.slots=spare_count[10:0]; item.span=9'(256-w);
          end
          PROFILE,WAIT_PROFILE:begin
              emit=SLIM?(phase==WAIT_PROFILE && geometry_done && geometry_ok):phase==PROFILE;
              item.p=p[2:0];item.q=q[2:0];item.x=x[8:0];item.y=y[8:0];
              item.a=a;item.b=b;item.last=narrow?0:r[3:0];item.trays=narrow?0:t[7:0];
              item.width=narrow?w[7:0]:8'(right_stock-left_stock);
              item.possible=interval_ok;
              if(SLIM)begin
                  item.slots=occupancy[10:0];item.rows=geometry_rows;
                  item.span=9'd256-{1'b0,item.width};
              end else begin
                  item.slots=narrow?11'((w+1)*(q-p+1)):11'(((p+q)*(q-p+1))/2);
                  item.span=narrow?9'(256-w):9'd256;
              end
          end
          CHECK_C,CHECK_BILL:begin
              emit=box_next;item.rows=grid_rows;item.width=w[7:0];
              item.slots=ways[10:0];item.span=9'(256-w);
          end
          default:emit=0;
        endcase
    end

    integer i;
    always @(posedge clk)begin
        if(!reset_n)begin
            phase<=IDLE;kind<=0;w<=1;mask<=2;p<=1;q<=2;
            x<=0;y<=0;t<=1;r<=0;ph<=0;period_value<=2;
            j<=1;base<=0;finish<=0;a<=0;b<=0;
            for(i=1;i<=7;i=i+1)z[i]<=0;
        end else case(phase)
          IDLE:if(start)phase<=SIMPLE;
          SIMPLE:begin
              if(w<255)w<=w+1;
              else begin
                  w<=1;kind<=kind+1;
                  if(kind==2)begin phase<=MASK;mask<=2;end
              end
          end
          MASK:begin
              if(mask>254)begin phase<=PERIOD;kind<=5;p<=1;period_value<=2;end
              else if(members<2)mask<=mask+2;
              else begin phase<=MASS;kind<=3;y<=0;end
          end
          MASS:begin
              if(y<255)y<=y+1;
              else begin phase<=ALIGN;kind<=4;t<=1;ph<=0;end
          end
          ALIGN:begin
              if(ph+1<period_len)ph<=ph+1;
              else begin
                  ph<=0;
                  if(t<ceildiv(255,mask_high))t<=t+1;
                  else begin phase<=MASK;mask<=mask+2;kind<=3;end
              end
          end
          PERIOD:begin
              if(period_value>top_period)begin
                  if(p<6)begin p<=p+1;period_value<=2*(p+1);end
                  else begin
                      phase<=WIDE_SET;p<=1;q<=2;kind<=6;r<=0;a<=0;b<=0;
                  end
              end else if(least_period(period_mask)!=period_value)period_value<=period_value+p;
              else begin phase<=SPARE;w<=1;ph<=0;end
          end
          SPARE:begin
              if(ph+1<limit_phase)ph<=ph+1;
              else if(w==255 || limit_phase<=0)begin phase<=PERIOD;period_value<=period_value+p;end
              else begin w<=w+1;ph<=0;end
          end
          WIDE_SET:begin
              if(ar+br>=(q-p)*r && ar+br<(q-p)*(r+1))begin
                  x<=0;y<=0;t<=1;phase<=PROFILE;
              end else if(!sb[36])b<=sb[35:0];
              else if({29'd0,b[2:0]}+1<p)b<=flat_seq(r,{29'd0,b[2:0]}+1);
              else if(!sa[36])begin a<=sa[35:0];b<=0;end
              else if((r+1)*(q-p)<=p+q-2)begin a<=0;b<=0;r<=r+1;end
              else begin a<=0;b<=0;w<=1;kind<=7;phase<=NARROW_SET;end
          end
          NARROW_SET:begin x<=a1;y<=b1;phase<=PROFILE;end
          PROFILE:phase<=go?WAIT_PROFILE:NEXT_PROFILE;
          WAIT_PROFILE:if(geometry_done)phase<=NEXT_PROFILE;
          NEXT_PROFILE:begin
              if(!narrow)begin
                  if(t<ceildiv(255,q))begin t<=t+1;phase<=PROFILE;end
                  else if(y+1<q-ar)begin y<=y+1;t<=1;phase<=PROFILE;end
                  else if(x+1<p-br)begin x<=x+1;y<=0;t<=1;phase<=PROFILE;end
                  else begin
                      phase<=WIDE_SET;
                      if(!sb[36])b<=sb[35:0];
                      else if({29'd0,b[2:0]}+1<p)b<=flat_seq(r,{29'd0,b[2:0]}+1);
                      else if(!sa[36])begin a<=sa[35:0];b<=0;end
                      else if((r+1)*(q-p)<=p+q-2)begin a<=0;b<=0;r<=r+1;end
                      else begin a<=0;b<=0;w<=1;kind<=7;phase<=NARROW_SET;end
                  end
              end else if(b1!=0 && y<q-p)begin y<=y+1;phase<=PROFILE;end
              else if(a1!=0 && x<q-p)begin x<=x+1;y<=b1;phase<=PROFILE;end
              else if(!sb[36])begin b<=sb[35:0];phase<=NARROW_SET;end
              else if(!sa[36])begin a<=sa[35:0];b<=0;phase<=NARROW_SET;end
              else if(w<6)begin w<=w+1;a<=0;b<=0;phase<=NARROW_SET;end
              else begin
                  a<=0;b<=0;r<=0;
                  if(p==6 && q==7)begin w<=1;mask<=2;kind<=8;phase<=BOX_MASK;end
                  else begin
                      if(q==7)begin p<=p+1;q<=p+2;end else q<=q+1;
                      kind<=6;phase<=WIDE_SET;
                  end
              end
          end
          BOX_MASK:begin
              if(mask>254)begin
                  if(w==6)phase<=DONE;else begin mask<=2;w<=w+1;end
              end else if(members<2)mask<=mask+2;
              else begin ph<=0;phase<=BOX_PHASE;end
          end
          BOX_PHASE:begin
              for(i=1;i<=7;i=i+1)z[i]<=0;
              if(ph>=min2(period_len,255-w+mask_low))begin mask<=mask+2;phase<=BOX_MASK;end
              else if(phase_l && phase_h && grid_ok)phase<=GRID;
              else ph<=ph+1;
          end
          GRID:begin
              j<=1;
              if(lo==0 && hi==w)phase<=SLIM?CHECK_T:CHECK_C;
              else phase<=NEXT_GRID;
          end
          CHECK_T:begin
              if(lb<=hb)phase<=NEXT_GRID;
              else if(j*mask_high+1>(j+1)*mask_low+w)begin j<=1;phase<=CHECK_C;end
              else j<=j+1;
          end
          CHECK_C:begin
              if(lb<=hb)begin
                  if(SLIM)begin base<=lb;finish<=hb;phase<=CHECK_BILL;end
                  else phase<=NEXT_GRID;
              end else if(2*j*mask_high+1>2*(j+1)*mask_low+w || j==9)phase<=NEXT_GRID;
              else j<=j+1;
          end
          CHECK_BILL:begin
              if(invoice_l==invoice_h)phase<=NEXT_GRID;
              else if(base<finish)base<=base+1;
              else if(2*j*mask_high+1>2*(j+1)*mask_low+w || j==9)phase<=NEXT_GRID;
              else begin j<=j+1;phase<=CHECK_C;end
          end
          NEXT_GRID:begin
              if(pivot==0)begin ph<=ph+1;phase<=BOX_PHASE;end
              else begin
                  for(i=1;i<=7;i=i+1)
                      if(i==pivot)z[i]<=z[i]+1;else if(i>pivot)z[i]<=0;
                  phase<=GRID;
              end
          end
          default:phase<=DONE;
        endcase
    end
endmodule
