`include "format.svh"
// New implementation of the first six published rules. All control comes
// from the public arithmetic sequence. No ID or observed match is an input.
module front #(parameter integer BITS=32, LANES=8)(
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
    integer jump,amount,lo,hi,a,diff,maxdiff,low,high;
    reg regular;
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
        regular=t>=q && t*q<=255;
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

    // Combine the sizes of neighboring phases. Upper and lower residues
    // use only the fixed divisors 1..7. Group locations remain consecutive.
    integer lane,j,first,n,smallest,largest,slots,chunk,each_count;
    reg left_hit,right_hit,admit;
    always @* begin
        emit=0;item='0;item.possible=1;
        section=state==SIMPLE?simple_kind[3:0]:state<=MASS?3:state==ALIGN?4:5;
        amount=0;jump=1;chunk=0;each_count=0;
        first=0;n=0;smallest=0;largest=0;slots=0;left_hit=0;right_hit=0;admit=0;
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
                item.kind=10;item.trays=t[7:0];item.x=L[8:0];
                if(BITS==33 || regular)begin
                    jump=L;
                    // One full period. Sum of f mod k over L phases is
                    // L*(k-1)/2, so use doubled integers and halve last.
                    if(BITS==33)amount=members*L*256;
                    else amount=(members*L*(512-2*t*(q-p)+(q-p)))/2;
                end else jump=smaller(L-ph,LANES);
            end
            if(state==SPARE)begin
                item.kind=11;item.p=m[2:0];item.x=period[8:0];item.width=w[7:0];
                item.rows[39:33]=allowed[7:1];jump=limit>ph?smaller(limit-ph,LANES):1;
            end
            if(state==ALIGN || state==SPARE)begin
                item.y=ph[8:0];item.span=jump[8:0];
            end
            if((state==ALIGN && BITS==32 && !regular) || (state==SPARE && ph<limit))begin
                for(lane=0;lane<LANES;lane=lane+1)begin
                    first=ph+lane;slots=0;left_hit=0;right_hit=0;smallest=256;largest=0;
                    for(j=1;j<=7;j=j+1)begin
                        if(state==SPARE && allowed[j])begin
                            n=(j-first%j)%j;
                            if(n==0)left_hit=1;
                            if((first+w)%j==0)right_hit=1;
                            slots=slots+w/j+((n<=w%j)?1:0);
                        end
                        if(state==ALIGN && mask[j])begin
                            n=j*t-first%j;
                            if(n<smallest)smallest=n;
                            if(n>largest)largest=n;
                        end
                    end
                    if(state==SPARE)begin
                        admit=left_hit && right_hit && !(BITS==32 && m==1 && w>6 &&
                           period%7==0 && period!=420 && first!=0 && (w+first)%7!=0);
                        each_count=admit ? slots:0;
                    end else each_count=largest<=255 && largest>smallest ? 256-largest+smallest:0;
                    if(lane<jump)chunk=chunk+each_count;
                end
                amount=chunk*(state==SPARE?256-w:members);
            end
            item.rows[32:0]={1'b0,amount[31:0]};
            emit=run&&amount>0;
        end
    end

    // Skip the loop's final PERIOD sentinel by using that same edge to
    // transfer control. The clock count includes this edge.
    assign final_tick=run && state==PERIOD && period>max_per && m==6;
    always @(posedge clk)begin
        if(!reset_n || !run)begin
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
              if(ph+jump<L)ph<=ph+jump;
              else begin
                  ph<=0;
                  if(t*q>=255)begin state<=MASK;mask<=mask+2;end
                  else t<=t+1;
              end
          end
          PERIOD:begin
              if(period>max_per)begin
                  if(m<6)begin m<=m+1;period<=2*(m+1);end
              end else if(cycle_length(allowed)!=period)period<=period+m;
              else begin state<=SPARE;w<=1;ph<=0;end
          end
          SPARE:begin
              if(ph+jump<limit)ph<=ph+jump;
              else if(w==255 || limit<=0)begin state<=PERIOD;period<=period+m;end
              else begin w<=w+1;ph<=0;end
          end
          default:state<=SIMPLE;
        endcase
    end
endmodule

// The existing tray and crate counters retain their exact inputs and order.
module walk #(parameter integer BITS=32, LANES=8)(
    input wire clk,reset_n,start,
    output reg emit, output wake_block_t item, output wire finished,
    output reg [4:0] phase,output reg [3:0] section
);
    localparam IDLE=0,LEAD=1,TRAYS=2,BOXES=3;
    wire lead_emit,tray_emit,tail_emit,lead_done,tray_done;
    wire [3:0] lead_section,tray_section;
    wake_block_t lead_item,tray_item,tail_item;
    front #(.BITS(BITS),.LANES(LANES)) head(
        .clk(clk),.reset_n(reset_n),.run(phase==LEAD),.emit(lead_emit),
        .item(lead_item),.final_tick(lead_done),.section(lead_section));
    windows #(.BITS(BITS)) trays(
        .clk(clk),.reset_n(reset_n),.run(phase==TRAYS),
        .emit(tray_emit),.item(tray_item),.finished(tray_done),.section(tray_section));
    skip #(.BITS(BITS)) tail(
        .clk(clk),.reset_n(reset_n),.run(phase==BOXES),
        .emit(tail_emit),.item(tail_item),.finished(finished),
        .testing(),.checking(),.quick(),.width(),.caps(),.phase_number());
    always @* begin
        case(phase)
          LEAD:begin emit=lead_emit;item=lead_item;section=lead_section;end
          TRAYS:begin emit=tray_emit;item=tray_item;section=tray_section;end
          BOXES:begin emit=tail_emit;item=tail_item;section=8;end
          default:begin emit=0;item='0;section=0;end
        endcase
    end
    always @(posedge clk)begin
        if(!reset_n)phase<=IDLE;
        else case(phase)
          IDLE:if(start)phase<=LEAD;
          LEAD:if(lead_done)phase<=TRAYS;
          TRAYS:if(tray_done)phase<=BOXES;
          default:phase<=BOXES;
        endcase
    end
endmodule
