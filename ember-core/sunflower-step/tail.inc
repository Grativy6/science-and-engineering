    // Only the 33-bit general reader can take this path. Every row
    // with at most three digits fits the first crate at base one.
    reg fits_one;
    integer row_k;
    always @* begin
        fits_one=1;
        for(row_k=1;row_k<=7;row_k=row_k+1)
            if(mask[row_k] && size[row_k]>3)fits_one=0;
    end

    integer j,q_low,p_high;
    integer kc,exclude,ways_here,slots_here,group_slots;
    reg ban_l,ban_h;
    always @* begin
        ways=0;rows=0;bottom=1;top=255-w;
        q_low=0;p_high=0;
        for(j=1;j<=7;j=j+1)begin
            low[j]=first[j]+(digit[j]>>1)*j;
            high[j]=low[j]+(digit[j][0]?j:0);
            rows[(j-1)*16+:16]=16'h00ff;
            if(mask[j])begin
                ways=ways+1+(digit[j][0]?1:0);
                rows[(j-1)*16+:16]={high[j][7:0],low[j][7:0]};
                if(j==q)q_low=low[j];
                if(j==p)p_high=high[j];
                if(2*(t-1)*j+1-low[j]>bottom)bottom=2*(t-1)*j+1-low[j];
                if(2*t*j-high[j]<top)top=2*t*j-high[j];
            end
        end
        item='0;item.kind=8;item.possible=1;item.rows=rows;item.slots=ways[10:0];
        item.span=9'(256-w);item.width=w[7:0];
        emit=state==TEST && bottom<=top;
        // When the q lower bound has passed the p upper bound, no
        // larger crate count can work for these particular endpoints.
        advance=state==TEST && (bottom<=top || 2*t*q+1-q_low>2*(t+1)*p-p_high);
        kc=0;exclude=0;ways_here=0;slots_here=0;group_slots=0;ban_l=0;ban_h=0;
        // INSERT_FAMILY
        emit=emit&&run;
    end
    assign finished=state==DONE;
    assign testing=run && state==TEST && t==1;
    assign checking=run && state==PREP && f<limit;
    assign quick=fits_one;
    assign width=w[2:0];assign caps=mask[7:1];assign phase_number=f[8:0];

    always @(posedge clk)begin
        if(!reset_n || !run)begin
            state<=SETUP;w<=1;mask<=2;f<=0;t<=1;
            for(i=1;i<=7;i=i+1)digit[i]<=0;
        end else case(state)
          SETUP:begin
              if(mask>254)begin
                  if(w==6)state<=DONE;
                  else begin w<=w+1;mask<=2;end
              end else if(count<2 || landing>=limit)mask<=mask+2;
              else begin f<=landing;state<=PREP;end
          end
          PREP:begin
              if(phase_ok && !fits_one)begin
                  for(i=1;i<=7;i=i+1)digit[i]<=next_digit[i];
                  state<=TEST;t<=1;
              end else if(landing>=limit)begin mask<=mask+2;state<=SETUP;end
              else f<=landing;
          end
          TEST:begin
              if(!advance)t<=t+1;
              else if(pivot!=0)begin
                  for(i=1;i<=7;i=i+1)digit[i]<=next_digit[i];
                  t<=1;
              end else if(landing>=limit)begin mask<=mask+2;state<=SETUP;end
              else begin f<=landing;state<=PREP;end
          end
          default:state<=DONE;
        endcase
    end
endmodule
