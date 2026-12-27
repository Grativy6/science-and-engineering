`include "format.svh"
// One phase lane. Old simple, mass and alignment logic from Shorter Shifts.
// Spare groups are counted by endpoint, then decoded in the original order.
module front #(parameter integer BITS=32, LANES=1)(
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
    integer survivors, step_period, scale, subtotal;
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


    // Count positions with a given right endpoint g=ph. All divisions
    // in a residue computation have fixed divisors after elaboration.
    function automatic integer prefix_count(input integer x,bits);
        integer i,v;
        begin
            v=0;
            for(i=1;i<=7;i=i+1)if(bits[i])v=v+(x+i-1)/i;
            prefix_count=v;
        end
    endfunction
    function automatic integer touches(input integer x,bits);
        integer i,hit;
        begin
            hit=0;
            for(i=1;i<=7;i=i+1)if(bits[i] && x%i==0)hit=1;
            touches=hit;
        end
    endfunction

    integer cnt,sum_f,sum_c,sum_fc,ncnt,nf,nc,nfc;
    integer bound,log_h,band_end,last_g,add_f,drop_f,ca,cd,cg,weight,height_bit;
    reg trim;
    always @* begin
        bound=254+m-(period==max_per?0:period);
        log_h=0;
        for(height_bit=0;height_bit<9;height_bit=height_bit+1)
            if(limit>(1<<height_bit))log_h=height_bit+1;
        band_end=smaller(smaller(255,bound),w+(7424>>log_h)-1);
        trim=BITS==32 && m==1 && period%7==0 && period!=420;
        if(trim && w<=6)band_end=smaller(6,band_end);
        last_g=smaller(bound,period-1+band_end);

        add_f=ph-w;drop_f=ph-band_end-1;
        ncnt=cnt;nf=sum_f;nc=sum_c;nfc=sum_fc;
        ca=prefix_count(add_f,allowed);cd=prefix_count(drop_f,allowed);
        cg=prefix_count(ph+1,allowed);
        if(add_f>=0 && add_f<period && touches(add_f,allowed)!=0)begin
            ncnt=ncnt+1;nf=nf+add_f;nc=nc+ca;nfc=nfc+add_f*ca;
        end
        if(drop_f>=0 && drop_f<period && touches(drop_f,allowed)!=0)begin
            ncnt=ncnt-1;nf=nf-drop_f;nc=nc-cd;nfc=nfc-drop_f*cd;
        end
        weight=0;
        if(trim && w>6 && ph%7!=0)begin
            // The original seven rule leaves only f=0 on this diagonal.
            if(ph<=band_end)weight=(256-ph)*cg;
        end else if(touches(ph,allowed)!=0)
            weight=(256-ph)*(ncnt*cg-nc)+nf*cg-nfc;
    end

    integer lane,j,first,n,smallest,largest,chunk,advance;
    reg complete;
    always @* begin
        emit=0;item='0;item.possible=1;
        section=state==SIMPLE?simple_kind[3:0]:state<=MASS?3:state==ALIGN?4:5;
        amount=0;chunk=0;complete=1;advance=0;
        first=0;n=0;smallest=0;largest=0;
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
            if(state==SPARE)begin
                item.kind=12;item.p=m[2:0];item.x=period[8:0];
                item.y=bound[8:0];item.width=w[7:0];item.trays=band_end[7:0];
                item.last=log_h[3:0];item.rows[39:33]=allowed[7:1];
                item.rows[52:40]=13'((band_end-w+1)<<log_h);
                complete=ph==last_g;
                amount=subtotal+weight;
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
            subtotal<=0;cnt<=0;sum_f<=0;sum_c<=0;sum_fc<=0;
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
              else begin state<=SPARE;w<=1;ph<=1;end
          end
          SPARE:begin
              if(!complete)begin
                  cnt<=ncnt;sum_f<=nf;sum_c<=nc;sum_fc<=nfc;
                  subtotal<=subtotal+weight;ph<=ph+1;
              end else begin
                  cnt<=0;sum_f<=0;sum_c<=0;sum_fc<=0;subtotal<=0;
                  if(band_end>=bound || band_end==255)begin
                      state<=PERIOD;period<=period+m;ph<=0;
                  end else begin w<=band_end+1;ph<=band_end+1;end
              end
          end
          default:state<=SIMPLE;
        endcase
    end
endmodule
