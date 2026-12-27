`include "format.svh"
// Compact replacement for Skip Ahead. The public mask, digit and endpoint
// enumeration below retains the original order. One crate count at a time.
// Only instantiate for the 32-bit format. The composer checks the width.
module skip #(parameter integer BITS=32)(
    input wire clk,reset_n,run,
    output reg emit,output wake_block_t item,output wire finished,
    output wire testing,checking,quick,
    output wire [2:0] width,output wire [6:0] caps,output wire [8:0] phase_number
);

    localparam SETUP=0,PREP=1,TEST=2,CRATE=3,BILL=4,DONE=5;
    reg [2:0] state;
    integer w,mask,f,t,base;
    reg witness;
    integer digit[1:7],next_digit[1:7];
    integer first[1:7],size[1:7];
    reg can_low[1:7],can_high[1:7],low_after[1:8],high_after[1:8],both_after[1:8];
    integer low[1:7],high[1:7],pivot,ways,next_pos;
    integer k,i,p,q,count,period_value,ceiling,limit;
    integer bottom,top,odd_max,even_min,lo_k,hi_k;
    reg single_crate,allowed,phase_ok,have_low,have_high,advance;
    reg [111:0] rows;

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
    // l=0 is possible only at the start of a digit range. h=w is possible
    // only at its end. Advancing can gain only one property, the high endpoint.
    function automatic integer choose_digit(
        input integer begin_at,n,
        input reg low_cap,high_cap,got_l,got_h,rest_l,rest_h,rest_both
    );
        reg a,b,ok;
        integer later;
        begin
            a=got_l || (low_cap && begin_at<=1);
            b=got_h || (high_cap && begin_at>=n-2);
            ok=(a&&b)||(a&&rest_h)||(b&&rest_l)||rest_both;
            later=n-2;
            if(begin_at>=n)choose_digit=-1;
            else if(ok)choose_digit=begin_at;
            else if(high_cap && begin_at<later &&
                    (got_l || (low_cap && later<=1) || rest_l))choose_digit=later;
            else choose_digit=-1;
        end
    endfunction

    // Any joint crate count c>=2 requires b >= 2*q*(c-1)+1-w
    // and b <= 2*k*c-high[k]. Their difference is largest at c=2.
    // At c=1 a stock of zero cannot be present, so b must be at least one.
    always @* begin
        p=8;q=1;count=0;
        for(k=1;k<=7;k=k+1)begin
            if(mask[k])begin
                if(k<p)p=k;
                q=k;count=count+1;
            end
        end
        period_value=least_period(mask);
        limit=period_value<255-w+p ? period_value : 255-w+p;
        single_crate=0;
        for(k=1;k<=7;k=k+1)begin
            first[k]=(k-f%k)%k;
            if(k==p && 2*q+1-w>4*k-first[k])single_crate=1;
        end
        allowed=!(single_crate && w==6);
        for(k=1;k<=7;k=k+1)begin
            size[k]=1;can_low[k]=0;can_high[k]=0;
            ceiling=2*k-1;
            if(!single_crate && 4*k-2*q+w-1>ceiling)ceiling=4*k-2*q+w-1;
            // With one crate and a five-peach spread only b=6 can bill alike.
            if(single_crate && w==5)ceiling=2*k-6;
            if(ceiling>w)ceiling=w;
            if(mask[k])begin
                if(first[k]>ceiling)begin allowed=0;size[k]=0;end
                else size[k]=2*((ceiling-first[k])/k)+1;
                can_low[k]=first[k]==0 && size[k]>0;
                can_high[k]=ceiling==w && (w+f)%k==0;
            end
        end
        // Does a suffix still have a way to supply zero, W, or both?
        low_after[8]=0;high_after[8]=0;both_after[8]=0;
        for(k=7;k>=1;k=k-1)begin
            low_after[k]=can_low[k]||low_after[k+1];
            high_after[k]=can_high[k]||high_after[k+1];
            both_after[k]=both_after[k+1] || (can_low[k]&&high_after[k+1]) ||
                          (can_high[k]&&low_after[k+1]) || (can_low[k]&&can_high[k]&&w==k);
        end
        phase_ok=allowed && both_after[1];

        // Highest possible carry pivot, then lexicographically least viable suffix.
        pivot=0;have_low=0;have_high=0;
        for(k=1;k<=7;k=k+1)begin
            next_pos=choose_digit(digit[k]+1,size[k],can_low[k],can_high[k],have_low,have_high,
                                  low_after[k+1],high_after[k+1],both_after[k+1]);
            if(next_pos>=0 && mask[k])pivot=k;
            have_low=have_low || (can_low[k] && digit[k]<=1);
            have_high=have_high || (can_high[k] && digit[k]>=size[k]-2);
        end
        if(state==PREP)pivot=0;
        have_low=0;have_high=0;
        for(k=1;k<=7;k=k+1)begin
            if(k<pivot)next_digit[k]=digit[k];
            else next_digit[k]=choose_digit(k==pivot?digit[k]+1:0,size[k],can_low[k],can_high[k],
                           have_low,have_high,low_after[k+1],high_after[k+1],both_after[k+1]);
            have_low=have_low || (can_low[k] && next_digit[k]<=1);
            have_high=have_high || (can_high[k] && next_digit[k]>=size[k]-2);
        end
    end

    // Bounds for this single crate count. At a compatible base all tray
    // counts must be 2t-1 or 2t. The lowest possible base is best for odd
    // unanimity and the highest for even. A tray veto always wins.
    integer j,odd_wall,q_low,p_high,light,heavy;
    reg fits,common,last_count,cheap,paid,visit;
    always @* begin
        ways=0;rows=0;lo_k=0;hi_k=0;q_low=0;p_high=0;
        bottom=1;top=255-w;odd_max=255-w;even_min=1;
        for(j=1;j<=7;j=j+1)begin
            low[j]=first[j]+(digit[j]>>1)*j;
            high[j]=low[j]+(digit[j][0]?j:0);
            rows[(j-1)*16+:16]=16'h00ff;
            odd_wall=(2*t-1)*j;
            if(mask[j])begin
                ways=ways+1+(digit[j][0]?1:0);
                rows[(j-1)*16+:16]={high[j][7:0],low[j][7:0]};
                if(low[j]==0)lo_k=j;
                if(high[j]==w && hi_k==0)hi_k=j;
                if(j==q)q_low=low[j];
                if(j==p)p_high=high[j];
                if(2*(t-1)*j+1-low[j]>bottom)bottom=2*(t-1)*j+1-low[j];
                if(2*t*j-high[j]<top)top=2*t*j-high[j];
                if(odd_wall-high[j]<odd_max)odd_max=odd_wall-high[j];
                if(odd_wall+1-low[j]>even_min)even_min=odd_wall+1-low[j];
            end
        end
        fits=bottom<=top;
        common=fits && (bottom<=odd_max || top>=even_min);
        // The lower bound at q grows faster than the upper bound at p.
        last_count=2*t*q+1-q_low>2*(t+1)*p-p_high;
        // Exact one-crate bands. At larger counts test one base per edge.
        cheap=t==1 && fits && (w<=4 || (w==5 && top>=6));
        light=150*base+205*t-(base<=(2*t-1)*lo_k?40:0);
        heavy=150*(base+w)+205*t-(base+w<=(2*t-1)*hi_k?40:0);
        paid=(light+999)/1000==(heavy+999)/1000;
        visit=t>1 && fits && !common && !witness;
        item='0;item.kind=8;item.possible=1;item.rows=rows;item.slots=ways[10:0];
        item.span=9'(256-w);item.width=w[7:0];
        emit=0;advance=0;
        if(state==TEST || state==CRATE)begin
            advance=common || (last_count && !visit);
            emit=run && !common && last_count && (witness || cheap);
        end else if(state==BILL)begin
            advance=last_count && (paid || base==top);
            emit=run && last_count && paid;
        end
    end
    assign finished=state==DONE;
    assign testing=run && state==TEST;
    assign checking=run && state==PREP && f<limit;
    assign quick=single_crate;
    assign width=w[2:0];assign caps=mask[7:1];assign phase_number=f[8:0];

    always @(posedge clk)begin
        if(!reset_n || !run)begin
            state<=SETUP;w<=1;mask<=2;f<=0;t<=1;base<=0;witness<=0;
            for(i=1;i<=7;i=i+1)digit[i]<=0;
        end else if(advance)begin
            t<=1;witness<=0;
            if(pivot==0)begin f<=f+1;state<=PREP;end
            else begin
                for(i=1;i<=7;i=i+1)digit[i]<=next_digit[i];
                state<=TEST;
            end
        end else case(state)
          SETUP:begin
              if(mask>254)begin
                  if(w==6)state<=DONE;
                  else begin w<=w+1;mask<=2;end
              end else if(count<2)mask<=mask+2;
              else begin f<=0;state<=PREP;end
          end
          PREP:begin
              if(f>=limit)begin mask<=mask+2;state<=SETUP;end
              else if(!phase_ok)f<=f+1;
              else begin
                  for(i=1;i<=7;i=i+1)digit[i]<=next_digit[i];
                  state<=TEST;
              end
          end
          TEST,CRATE:begin
              if(visit)begin base<=bottom;state<=BILL;end
              else begin
                  witness<=witness || cheap;
                  t<=t+1;state<=CRATE;
              end
          end
          BILL:begin
              if(paid || base==top)begin
                  witness<=witness || paid;
                  t<=t+1;state<=CRATE;
              end else base<=base+1;
          end
          default:state<=DONE;
        endcase
    end
endmodule
