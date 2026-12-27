`include "format.svh"
// The key cannot affect traversal. The interval match and arithmetic fields
// remain private. All keys go through the same divider and seven lane times.
module resolve #(parameter integer BITS=32)(
    input wire clk,reset_n,start,bound,stop,
    input wire [BITS-1:0] key,
    input wire emit,finished,input wake_block_t item,
    output wake_fields_t cert,
    output wire match_here,valid,failed,output reg [2:0] stage
);
    localparam IDLE=0,SEARCH=1,DIVIDE=2,SELECT=3,LATCH=4,GOOD=5,BAD=6;
    reg [32:0] original,cursor,quot;
    reg [8:0] rem;
    reg [5:0] count;
    reg found,bad,selected;
    reg [2:0] lane,k;
    reg [7:0] rel;
    wake_block_t winner;
    wire [32:0] source={{(33-BITS){1'b0}},key};
    wire [32:0] limit=cursor+33'(item.slots)*33'(item.span);
    assign match_here=stage==SEARCH && emit && original>=cursor && original<limit;
    assign valid=stage==GOOD;
    assign failed=stage==BAD;
    wire [9:0] shifted={rem,quot[32]};
    wire accept=shifted>={1'b0,winner.span};
    wire [9:0] reduced=accept?shifted-{1'b0,winner.span}:shifted;

    // One unit ramp for every level, evaluated by the old gate after boot.
    function automatic [20:0] slopes(input [35:0] s,input integer len);
        integer level,j,amount,prev,now;
        begin
            slopes=0;slopes[2:0]=s[2:0];
            for(level=1;level<=6;level=level+1)begin
                amount=0;prev={29'b0,s[2:0]};
                for(j=1;j<=11;j=j+1)begin
                    now={29'b0,s[3*j+:3]};
                    if(j<=len && now-prev>=level)amount=amount+1;
                    prev=now;
                end
                slopes[3*level+:3]=amount[2:0];
            end
        end
    endfunction
    wire [31:0] len=winner.kind==7 ? {24'b0,winner.width}:{28'b0,winner.last};
    integer j,ii,first,n,pos,ord,lo,hi,width,low,high,x,y,t;
    reg direct;
    always @* begin
        j={29'b0,lane}+1;ii={29'b0,lane}*16;ord=quot[31:0];
        lo={24'd0,winner.rows[ii+:8]};hi={24'd0,winner.rows[ii+8+:8]};
        low={29'd0,winner.p};high={29'd0,winner.q};
        width={24'd0,winner.width};x={23'd0,winner.x};y={23'd0,winner.y};t={24'd0,winner.trays};
        first=0;pos=0;n=0;direct=0;
        if(winner.kind<=2 || (BITS==33 && winner.kind==7))begin
            direct=1;
            n=high-low+1;
            if(n<=0)n=1;
            pos=ord/n;
            first=low+ord%n;
        end else if(winner.kind==5)begin
            first=(j-y%j)%j;
            if(j>=low && x%j==0 && first<=width)n=1+(width-first)/j;
            pos=first+ord*j;
        end else if(BITS==33 && winner.kind==6)begin
            if(j>=low&&j<=high)n=j;
            pos=t*j-ord-((t-1)*low+1+x);
        end else if(lo<=hi)begin
            if(winner.kind==6 || winner.kind==7)begin
                n=hi-lo+1;pos=lo+ord;
            end else begin
                n=hi==lo?1:2;pos=ord==0?lo:hi;
            end
        end
    end

    integer i;
    always @(posedge clk)begin
        if(!reset_n)begin
            stage<=IDLE;original<=0;cursor<=1;quot<=0;rem<=0;count<=0;
            found<=0;bad<=0;selected<=0;lane<=0;k<=0;rel<=0;winner<='0;cert<='0;
        end else begin
            if(stage!=IDLE && stage<GOOD && (!bound || stop || source!=original))bad<=1;
            case(stage)
              IDLE:if(start)begin
                  original<=source;bad<=!bound||stop||source==0;stage<=SEARCH;
              end
              SEARCH:begin
                  if(emit)begin
                      cursor<=limit;
                      if(match_here)begin
                          found<=1;winner<=item;quot<=original-cursor;
                          if(found||!item.possible)bad<=1;
                      end
                  end
                  if(finished)begin
                      if(!found || cursor!=(BITS==32 ? 33'd4201456088 : 33'd7433170328))bad<=1;
                      stage<=DIVIDE;
                  end
              end
              DIVIDE:begin
                  quot<={quot[31:0],accept};
                  rem<=reduced[8:0];
                  count<=count+1'b1;
                  if(count==32)stage<=SELECT;
              end
              SELECT:begin
                  if(!selected)begin
                      if(direct || ord<n)begin
                          selected<=1;
                          if(direct)k<=first[2:0];else k<=j[2:0];
                          rel<=pos[7:0];
                          if(pos<0 || pos>width)bad<=1;
                      end else quot<=quot-{1'b0,n[31:0]};
                  end
                  if(lane==6)stage<=LATCH;else lane<=lane+1'b1;
              end
              LATCH:begin
                  if(bad || !selected || k==0 || winner.width==0 ||
                     rem+{1'b0,winner.width}>255 || !bound || stop || source!=original)stage<=BAD;
                  else begin
                      cert.origin<=original-{24'd0,rem};
                      cert.width<=winner.width;cert.rel<=rel;cert.capacity<=k;
                      cert.mode<=winner.kind;cert.p<=winner.p;cert.q<=winner.q;
                      cert.x<=winner.x;cert.y<=winner.y;cert.trays<=winner.trays;cert.last<=winner.last;
                      cert.aa<=slopes(winner.a,len);cert.bb<=slopes(winner.b,len);
                      cert.ranges<=winner.rows;
                      if(winner.kind==1 || winner.kind==2)begin
                          for(i=1;i<=7;i=i+1)
                            cert.ranges[16*(i-1)+:16]<=i=={29'b0,k}?{winner.width,8'd0}:16'h00ff;
                      end
                      stage<=GOOD;
                  end
              end
              GOOD:stage<=GOOD;
              default:stage<=BAD;
            endcase
        end
    end
endmodule
