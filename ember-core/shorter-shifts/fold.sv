`include "format.svh"
// The order and public inputs match Under a Million. The only new stored
// quantities are a running weight and a reflection point for the next width.
module front #(parameter integer BITS=32, LANES=2)(
    input wire clk,reset_n,run,
    output reg emit,output wake_block_t item,output wire final_tick,
    output reg [3:0] section
);
    localparam SIMPLE=0,MASK=1,MASS=2,ALIGN=3,PERIOD=4,SPARE=5;
    reg [2:0] state;
    integer simple_kind,w,mask,t,ph,m,period;
    function automatic integer cycle_length(input integer bits);
        integer v;
        begin
            if(bits[4])v=4;else if(bits[2]||bits[6])v=2;else v=1;
            if(bits[3]||bits[6])v=v*3;
            if(bits[5])v=v*5;
            if(bits[7])v=v*7;
            cycle_length=v;
        end
    endfunction
    function automatic integer smaller(input integer x,y);
        smaller=x<y?x:y;
    endfunction

    integer k,p,q,L,limit,max_per,active,allowed,members;
    integer amount,lo,hi,a,diff,maxdiff,low,high;
    integer survivors, step_period, scale, pivot, subtotal;
    reg regular;

    // Divide the full period by the period of its surviving capacities.
    // Each missing prime power can be supplied by a constant multiplier.
    function automatic integer quotient(input integer full, part);
        integer v;
        begin
            v=1;
            if((full[2]||full[4]||full[6]) && !(part[2]||part[4]||part[6]))v=v*2;
            if(full[4] && !part[4])v=v*2;
            if((full[3]||full[6]) && !(part[3]||part[6]))v=v*3;
            if(full[5] && !part[5])v=v*5;
            if(full[7] && !part[7])v=v*7;
            quotient=v;
        end
    endfunction
    always @* begin
        p=8;q=1;members=0;active=0;allowed=0;
        for(k=1;k<=7;k=k+1)begin
            if(mask[k])begin
                if(k<p)p=k;
                q=k;members=members+1;
            end
            if(k>=m)begin
                active[k]=1;
                if(period%k==0)allowed[k]=1;
            end
        end
        L=cycle_length(mask);max_per=cycle_length(active);
        limit=smaller(period,255-w+m);
        if(period!=max_per)limit=smaller(limit,255-w+m-period);
        // The interior values cannot matter if every one of their possible
        // counts is bracketed by the p and q counts. Keep every owner.
        survivors=0;
        for(k=1;k<=7;k=k+1)begin
            if(mask[k] && (k==p || k==q || (k-p)*t<k-1 || (q-k)*t<q-1))
                survivors[k]=1;
        end
        step_period=cycle_length(survivors);
        scale=quotient(mask,survivors);
        regular=(survivors==((1<<p)|(1<<q))) && t*(q-p)>q-1 && t*q<=255;
        // For common mass, a k-tray stock must be y-4*diff, using
        // t+15*diff trays. At most one diff per k fits this q-tray band.
        lo=(t-1)*q+1;hi=smaller(255,t*q);maxdiff=0;
        diff=0;a=0;low=0;high=0;
        for(k=1;k<=7;k=k+1)if(state==MASS && mask[k])begin
            a=15*k+4;
            diff=((q-k)*t+k-1)/(15*k+4);
            low=(t-1)*k+1+diff*a;
            high=t*k+diff*a;
            if(lo<low)lo=low;
            if(hi>high)hi=high;
            if(maxdiff<diff)maxdiff=diff;
        end
    end


    // If f is the current left endpoint, the next one strictly after f
    // must be the first positive step to a multiple of some allowed k.
    function automatic integer after_left(input integer f, permitted);
        integer i,best,candidate;
        begin
            best=f+8;
            for(i=1;i<=7;i=i+1)begin
                candidate=f+i-f%i;
                if(permitted[i] && candidate<best)best=candidate;
            end
            after_left=best;
        end
    endfunction

    integer lane,j,first,n,smallest,largest,slots,chunk,again;
    integer low_end,high_end,second,twin,advance,tail,extra;
    reg right_hit,trim,complete;
    always @* begin
        emit=0;item='0;item.possible=1;
        section=state==SIMPLE?simple_kind[3:0]:state<=MASS?3:state==ALIGN?4:5;
        amount=0;chunk=0;complete=1;advance=0;
        first=0;n=0;smallest=0;largest=0;slots=0;right_hit=0;
        twin=0;again=0;tail=0;extra=0;
        low_end=smaller(limit,pivot/2+1);
        high_end=smaller(limit,(pivot+period)/2+1);
        second=after_left(pivot,allowed);
        trim=BITS==32 && m==1 && w>6 && period%7==0 && period!=420;
        if(state==SIMPLE)begin
            emit=run;item.kind=simple_kind[3:0];item.p=1;item.q=7;
            item.width=w[7:0];item.slots=11'(7*(w+1));item.span=9'(256-w);
        end else begin
            item.p=p[2:0];item.q=q[2:0];item.rows[39:33]=mask[7:1];
            if(state==MASS)begin
                item.kind=9;
                if(BITS==33)begin
                    item.span=256;amount=members*256*256;
                end else if(lo<=hi && maxdiff>0)begin
                    item.y=lo[8:0];item.span=9'(hi-lo+1);
                    amount=members*(hi-lo+1)*(256-4*maxdiff);
                end
            end
            if(state==ALIGN)begin
                item.kind=10;item.trays=t[7:0];item.x=L[8:0];item.span=L[8:0];
                if(BITS==33)amount=members*L*256;
                else if(regular)amount=(members*L*(512-2*t*(q-p)+(q-p)))/2;
                else begin
                    for(lane=0;lane<LANES;lane=lane+1)begin
                        first=ph+lane;smallest=256;largest=0;
                        for(j=1;j<=7;j=j+1)if(survivors[j])begin
                            n=j*t-first%j;
                            if(n<smallest)smallest=n;
                            if(n>largest)largest=n;
                        end
                        if(first<step_period && largest<=255 && largest>smallest)
                            chunk=chunk+256-largest+smallest;
                    end
                    advance=ph+LANES;
                    complete=advance>=step_period;
                    amount=(subtotal+chunk)*scale*members;
                end
            end
            if(state==SPARE && limit>0)begin
                item.kind=11;item.p=m[2:0];item.x=period[8:0];item.width=w[7:0];
                item.rows[39:33]=allowed[7:1];item.span=limit[8:0];
                if(m==1 && !trim)begin
                    // The unit capacity witnesses both ends. Count all starts
                    // by full residue cycles and the actual (possibly short) tail.
                    for(j=1;j<=7;j=j+1)if(allowed[j])begin
                        tail=limit%j;
                        extra=tail+w%j-j;
                        chunk=chunk+limit*(w/j)+(limit/j)*(1+w%j)
                              +(tail>0?1:0)+(extra>0?extra:0);
                    end
                end else begin
                    advance=ph;
                    for(lane=0;lane<LANES;lane=lane+1)begin
                        first=advance;
                        if(first<(trim?limit:high_end))begin
                            slots=0;right_hit=0;
                            for(j=1;j<=7;j=j+1)if(allowed[j])begin
                                n=(j-first%j)%j;
                                if((first+w)%j==0)right_hit=1;
                                slots=slots+w/j+((n<=w%j)?1:0);
                            end
                            if(trim)begin
                                // The seven filter breaks reflection symmetry.
                                chunk=chunk+slots;
                                advance=first==0?7-w%7:first+7;
                            end else begin
                                twin=(first<=pivot?pivot:pivot+period)-first;
                                if(right_hit)chunk=chunk+slots*((twin>first && twin<limit)?2:1);
                                again=after_left(first,allowed);
                                advance=(first<=pivot && again>=low_end)?second:again;
                            end
                        end
                    end
                    complete=advance>=(trim?limit:high_end);
                end
                amount=(subtotal+chunk)*(256-w);
            end
            item.rows[32:0]={1'b0,amount[31:0]};
            emit=run && complete && amount>0;
        end
    end

    // Skip the loop's final PERIOD sentinel by using that same edge to
    // transfer control. The clock count includes this edge.
    assign final_tick=run && state==PERIOD && period>max_per && m==6;
    always @(posedge clk)begin
        if(!reset_n || !run)begin
            subtotal<=0;pivot<=0;
            state<=SIMPLE;simple_kind<=0;w<=1;mask<=2;t<=1;ph<=0;m<=1;period<=2;
        end else case(state)
          SIMPLE:begin
              if(w<255)w<=w+1;
              else begin
                  w<=1;
                  if(simple_kind==2)state<=MASK;
                  else simple_kind<=simple_kind+1;
              end
          end
          MASK:begin
              if(mask>254)state<=PERIOD;
              else if(members<2)mask<=mask+2;
              else begin t<=1;state<=MASS;end
          end
          MASS:begin
              if(BITS==33 || t*q>=255)begin state<=ALIGN;t<=1;ph<=0;end
              else t<=t+1;
          end
          ALIGN:begin
              if(!complete)begin ph<=advance;subtotal<=subtotal+chunk;end
              else begin
                  ph<=0;subtotal<=0;
                  if(t*q>=255)begin state<=MASK;mask<=mask+2;end
                  else t<=t+1;
              end
          end
          PERIOD:begin
              if(period>max_per)begin
                  if(m<6)begin m<=m+1;period<=2*(m+1);end
              end else if(cycle_length(allowed)!=period)period<=period+m;
              else begin state<=SPARE;w<=1;ph<=0;pivot<=period-1;end
          end
          SPARE:begin
              if(!complete)begin ph<=advance;subtotal<=subtotal+chunk;end
              else begin
                  subtotal<=0;ph<=0;
                  if(w==255 || limit<=0)begin state<=PERIOD;period<=period+m;end
                  else begin w<=w+1;pivot<=pivot==0?period-1:pivot-1;end
              end
          end
          default:state<=SIMPLE;
        endcase
    end
endmodule
