// Seven capacity lanes work on one slope argument per tick. First intersect
// the implied intervals, then check that the recorded extrema are attained.
module envelopes(
    input wire clk,reset_n,go,narrow,
    input integer p,q,w,x,y,t,r,
    input wire [35:0] a,b,
    output wire done, output reg pass,
    output reg [111:0] rows, output integer occupancy
);
    localparam IDLE=0,LIMIT=1,TIGHT=2,RETURN=3;
    reg [1:0] phase;
    integer lo[1:7],hi[1:7],step_no;
    integer left[1:7],right[1:7],edge_l,edge_h,last_j,k,i,aa,bb;
    reg valid,low_hit,high_hit,low_end,high_end;
    always @* begin
        aa={29'b0,a[step_no*3+:3]};bb={29'b0,b[step_no*3+:3]};
        edge_l=narrow?0:(t-1)*p+1+x;edge_h=narrow?w:q*t-y;
        last_j=narrow?w:r;
        low_hit=0;high_hit=0;low_end=0;high_end=0;
        valid=1;occupancy=0;rows=0;
        for(k=1;k<=7;k=k+1)begin
            left[k]=(narrow ? 0 : (t-1)*k+1)+aa-(q-k)*step_no;
            right[k]=(narrow ? w : t*k)+(k-p)*step_no-bb;
            rows[16*(k-1)+:16]=16'h00ff;
            if(k>=p && k<=q && lo[k]<=hi[k])begin
                if(lo[k]==left[k])low_hit=1;
                if(hi[k]==right[k])high_hit=1;
                if(lo[k]==edge_l && (!narrow || k==q-x))low_end=1;
                if(hi[k]==edge_h && (!narrow || k==p+y))high_end=1;
                rows[16*(k-1)+:8]=8'(lo[k]-edge_l);
                rows[16*(k-1)+8+:8]=8'(hi[k]-edge_l);
                occupancy=occupancy+hi[k]-lo[k]+1;
            end else if(k==p || k==q)valid=0;
        end
        valid=valid && low_hit && high_hit && low_end && high_end;
    end
    assign done=phase==RETURN;
    always @(posedge clk)begin
        if(!reset_n)begin
            phase<=IDLE;pass<=0;step_no<=0;
            for(i=1;i<=7;i=i+1)begin lo[i]<=0;hi[i]<=0;end
        end else case(phase)
          IDLE:if(go)begin
              pass<=1;step_no<=narrow?1:0;phase<=LIMIT;
              for(i=1;i<=7;i=i+1)begin
                  lo[i]<=edge_l+((narrow && i>q-x)?1:0);
                  hi[i]<=edge_h-((narrow && i<p+y)?1:0);
              end
          end
          LIMIT:begin
              for(i=1;i<=7;i=i+1)begin
                  if(lo[i]<left[i])lo[i]<=left[i];
                  if(hi[i]>right[i])hi[i]<=right[i];
              end
              if(step_no==last_j)begin step_no<=narrow?1:0;phase<=TIGHT;end
              else step_no<=step_no+1;
          end
          TIGHT:begin
              if(!valid)pass<=0;
              if(step_no==last_j)phase<=RETURN;
              else step_no<=step_no+1;
          end
          default:phase<=IDLE;
        endcase
    end
endmodule
